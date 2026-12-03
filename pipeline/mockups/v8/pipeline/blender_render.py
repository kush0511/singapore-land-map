"""Runs INSIDE Blender:  blender -b --factory-startup -P blender_render.py -- job.json

job.json = {"scenes": [{"npz": ..., "meta": scene.json path, "cameras": [{"out": x.exr, "w": .., "h": ..,
            "elev": deg, "azim": deg (0 = looking north), "width_m": .., "target": [x, y, z]}],
            "sun": {"azim": deg (direction the light comes FROM), "elev": deg}}]}

One mesh, one cel material:
  colour  = face attribute 'col' (or the ground texture where pat == 9)
  tone    = 3 flat bands from one sun (lit top / mid / shadow side, cast shadows included), no specular/GI
  facade  = pat 1/2/3 adds a few flat floor stripes / mullions on walls (spacing band_m model metres)
Writes a multilayer EXR per camera: Combined + Depth + Normal + AOVs 'bid' (outline id) and 'ink'.
"""
import json
import math
import sys
import time

import bpy
import numpy as np
from mathutils import Euler, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
JOB = json.load(open(argv[0]))


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.film_transparent = False
    ee = sc.eevee
    for k, v in (("taa_render_samples", 16), ("use_shadows", True), ("shadow_ray_count", 1), ("shadow_step_count", 6),
                 ("use_raytracing", False), ("use_gtao", False), ("use_bloom", False),
                 ("shadow_resolution_scale", 1.0), ("shadow_pool_size", "1024")):
        try:
            setattr(ee, k, v)
        except Exception:  # noqa: BLE001
            pass
    w = bpy.data.worlds.new("w")
    w.color = (0, 0, 0)
    sc.world = w
    vl = sc.view_layers[0]
    vl.use_pass_z = True
    vl.use_pass_normal = True
    for nm in ("bid", "ink_none", "ink_blue", "ink_soft"):
        a = vl.aovs.add()
        a.name = nm
        a.type = "VALUE"
    sc.render.image_settings.media_type = "MULTI_LAYER_IMAGE"
    sc.render.image_settings.file_format = "OPEN_EXR_MULTILAYER"
    sc.render.image_settings.color_depth = "32"
    return sc


def make_mesh(npz, meta):
    d = np.load(npz)
    V, F = d["V"], d["F"]
    nv, nf = len(V), len(F)
    me = bpy.data.meshes.new("scene")
    me.vertices.add(nv)
    me.vertices.foreach_set("co", V.ravel())
    me.loops.add(nf * 3)
    me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.add(nf)
    me.polygons.foreach_set("loop_start", np.arange(0, nf * 3, 3, dtype=np.int32))
    me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", d["sm"].astype(bool))
    col = np.c_[d["col"], np.ones(nf, np.float32)]
    a = me.attributes.new("col", "FLOAT_COLOR", "FACE")
    a.data.foreach_set("color", col.ravel())
    for nm, arr in (("pat", d["pat"].astype(np.float32)), ("bid", d["bid"].astype(np.float32)),
                    ("ink", d["ink"].astype(np.float32))):
        at = me.attributes.new(nm, "FLOAT", "FACE")
        at.data.foreach_set("value", arr)
    ob = bpy.data.objects.new("scene", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(make_material(meta))
    return ob


def make_material(meta):
    m = bpy.data.materials.new("cel")
    try:
        m.use_nodes = True
    except Exception:  # noqa: BLE001
        pass
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    N = nt.nodes.new
    L = nt.links.new

    def attr(name):
        a = N("ShaderNodeAttribute")
        a.attribute_type = "GEOMETRY"
        a.attribute_name = name
        return a

    def math_(op, a, b=None, c=None):
        n = N("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L(v, n.inputs[i])
        return n.outputs[0]

    def mix(fac, a, b):
        n = N("ShaderNodeMix")
        n.data_type = "RGBA"
        L(fac, n.inputs["Factor"]) if not isinstance(fac, (int, float)) else None
        if isinstance(fac, (int, float)):
            n.inputs["Factor"].default_value = fac
        for sock, v in ((n.inputs[6], a), (n.inputs[7], b)):
            if isinstance(v, tuple):
                sock.default_value = v
            else:
                L(v, sock)
        return n.outputs[2]

    geo = N("ShaderNodeNewGeometry")
    col = attr("col")
    pat = attr("pat")
    bid = attr("bid")
    ink = attr("ink")
    # ---- ground texture where pat == 9
    sep = N("ShaderNodeSeparateXYZ")
    L(geo.outputs["Position"], sep.inputs[0])
    bx0, by0, bx1, by1 = meta["tex"]["bounds"]
    u = math_("DIVIDE", math_("SUBTRACT", sep.outputs[0], bx0), bx1 - bx0)
    v = math_("DIVIDE", math_("SUBTRACT", sep.outputs[1], by0), by1 - by0)
    comb = N("ShaderNodeCombineXYZ")
    L(u, comb.inputs[0])
    L(v, comb.inputs[1])
    tex = N("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(meta["tex"]["path"])
    tex.interpolation = "Linear"
    tex.extension = "EXTEND"
    L(comb.outputs[0], tex.inputs[0])
    isg = math_("COMPARE", pat.outputs["Fac"], 9.0, 0.5)
    base = mix(isg, col.outputs["Color"], tex.outputs["Color"])
    # ---- facade stripes on walls (pat 1..3), only where |n.z| small
    nsep = N("ShaderNodeSeparateXYZ")
    L(geo.outputs["Normal"], nsep.inputs[0])
    wall = math_("LESS_THAN", math_("ABSOLUTE", nsep.outputs[2]), 0.35)
    band_m = float(meta.get("band_m", 0.0))
    if band_m > 0:
        zmod = math_("DIVIDE", math_("SUBTRACT", sep.outputs[2], meta["T"]), meta["zx"] * band_m)
        stripe = math_("LESS_THAN", math_("FRACT", zmod), 0.26)
        hz = math_("MULTIPLY", stripe, math_("GREATER_THAN", pat.outputs["Fac"], 0.5))
        hz = math_("MULTIPLY", hz, math_("LESS_THAN", pat.outputs["Fac"], 8.5))
        # vertical mullions for pat 2/3
        xy = math_("ADD", sep.outputs[0], sep.outputs[1])
        vm = math_("LESS_THAN", math_("FRACT", math_("DIVIDE", xy, band_m * 0.9)), 0.16)
        vm = math_("MULTIPLY", vm, math_("GREATER_THAN", pat.outputs["Fac"], 1.5))
        vm = math_("MULTIPLY", vm, math_("LESS_THAN", pat.outputs["Fac"], 8.5))
        st = math_("MINIMUM", math_("ADD", hz, vm), 1.0)
        st = math_("MULTIPLY", st, wall)
        # pat 4: diamond lattice on any surface (Esplanade sunshades, gridshell domes)
        zz = math_("DIVIDE", math_("SUBTRACT", sep.outputs[2], meta["T"]), meta["zx"])
        d1 = math_("LESS_THAN", math_("FRACT", math_("DIVIDE", math_("ADD", xy, zz), band_m * 0.55)), 0.14)
        d2 = math_("LESS_THAN", math_("FRACT", math_("DIVIDE", math_("SUBTRACT", math_("SUBTRACT", sep.outputs[0],
                                                                                         sep.outputs[1]), zz),
                                                        band_m * 0.55)), 0.14)
        lat = math_("MINIMUM", math_("ADD", d1, d2), 1.0)
        is4 = math_("COMPARE", pat.outputs["Fac"], 4.0, 0.5)
        st = math_("MAXIMUM", math_("MULTIPLY", st, math_("SUBTRACT", 1.0, is4)), math_("MULTIPLY", lat, is4))
        # pat 5: 'durian' spikes (Esplanade): a fine three-way triangle lattice, darker, so the shells read as a
        # field of small pointed sunshades rather than a smooth dome
        sp_m = band_m * 0.32
        e1 = math_("LESS_THAN", math_("FRACT", math_("DIVIDE", math_("ADD", xy, zz), sp_m)), 0.26)
        e2 = math_("LESS_THAN", math_("FRACT", math_("DIVIDE", math_("SUBTRACT", math_("SUBTRACT", sep.outputs[0],
                                                                                         sep.outputs[1]), zz),
                                                        sp_m)), 0.26)
        e3 = math_("LESS_THAN", math_("FRACT", math_("DIVIDE", zz, sp_m * 0.62)), 0.22)
        spk = math_("MINIMUM", math_("ADD", math_("ADD", e1, e2), e3), 1.0)
        is5 = math_("COMPARE", pat.outputs["Fac"], 5.0, 0.5)
        st5 = math_("MULTIPLY", spk, is5)
        st = math_("MULTIPLY", st, math_("SUBTRACT", 1.0, is5))      # no facade stripes on spike shells
        dark = math_("SUBTRACT", math_("SUBTRACT", 1.0, math_("MULTIPLY", st, 0.13)), math_("MULTIPLY", st5, 0.30))
    else:
        dark = None
    # ---- cel lighting: diffuse -> shader to RGB -> constant ramp (3 bands)
    dif = N("ShaderNodeBsdfDiffuse")
    dif.inputs["Color"].default_value = (1, 1, 1, 1)
    s2r = N("ShaderNodeShaderToRGB")
    L(dif.outputs[0], s2r.inputs[0])
    ramp = N("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.0, (0.66, 0.68, 0.76, 1)      # shadow side: slightly cool
    el[1].position, el[1].color = 0.22, (0.85, 0.85, 0.87, 1)     # mid (lit wall)
    e3 = el.new(0.66)
    e3.color = (1, 1, 1, 1)                                        # lit top
    bw = N("ShaderNodeRGBToBW")
    L(s2r.outputs[0], bw.inputs[0])
    L(bw.outputs[0], ramp.inputs[0])
    lit = N("ShaderNodeMix")
    lit.data_type = "RGBA"
    lit.blend_type = "MULTIPLY"
    lit.inputs["Factor"].default_value = 1.0
    L(base, lit.inputs[6])
    L(ramp.outputs[0], lit.inputs[7])
    out_col = lit.outputs[2]
    if dark is not None:
        mul = N("ShaderNodeVectorMath")
        mul.operation = "SCALE"
        L(out_col, mul.inputs[0])
        L(dark, mul.inputs["Scale"])
        out_col = mul.outputs[0]
    em = N("ShaderNodeEmission")
    L(out_col, em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.0
    o = N("ShaderNodeOutputMaterial")
    L(em.outputs[0], o.inputs["Surface"])
    # ink classes as separate coverage AOVs (anti-aliasing blends values, so never encode classes in one number)
    outs = [("bid", bid.outputs["Fac"])]
    for nm, val in (("ink_none", 2.0), ("ink_blue", 1.0), ("ink_soft", 3.0)):
        outs.append((nm, math_("COMPARE", ink.outputs["Fac"], val, 0.25)))
    for nm, src in outs:
        a = N("ShaderNodeOutputAOV")
        a.aov_name = nm
        L(src, a.inputs["Value"])
    return m


def add_sun(azim, elev, angle=0.0):
    sc = bpy.context.scene
    lt = bpy.data.lights.new("sun", "SUN")
    lt.energy = 1.0
    lt.angle = math.radians(angle)
    for k_, v_ in (("shadow_maximum_resolution", 0.001), ("shadow_filter_radius", 0.0), ("use_shadow_jitter", False),
                   ("shadow_softness_factor", 0.0)):
        try:
            setattr(lt, k_, v_)
        except Exception:  # noqa: BLE001
            pass
    ob = bpy.data.objects.new("sun", lt)
    sc.collection.objects.link(ob)
    a, e = math.radians(azim), math.radians(elev)
    to_sun = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
    ob.rotation_euler = to_sun.to_track_quat("Z", "Y").to_euler()
    return ob


def add_camera(c):
    sc = bpy.context.scene
    cd = bpy.data.cameras.new("cam")
    cd.type = "ORTHO"
    cd.ortho_scale = c["width_m"]
    cd.clip_start = 1.0
    cd.clip_end = 400000.0
    ob = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(ob)
    e, az = math.radians(c["elev"]), math.radians(c.get("azim", 0.0))
    ob.rotation_euler = Euler((math.pi / 2 - e, 0.0, -az), "XYZ")
    tgt = Vector(c["target"])
    fwd = Vector((math.sin(az) * math.cos(e), math.cos(az) * math.cos(e), -math.sin(e)))
    ob.location = tgt - fwd * 100000.0
    sc.camera = ob
    sc.render.resolution_x, sc.render.resolution_y = int(c["w"]), int(c["h"])
    sc.render.resolution_percentage = 100
    return ob


for S in JOB["scenes"]:
    t0 = time.time()
    sc = reset()
    meta = json.load(open(S["meta"]))
    ob = make_mesh(S["npz"], meta)
    sun = S.get("sun", {"azim": 215.0, "elev": 52.0})
    add_sun(sun["azim"], sun["elev"])
    print(f"[blender] scene built {time.time() - t0:.1f}s ({len(ob.data.polygons)} faces)", flush=True)
    for c in S["cameras"]:
        t1 = time.time()
        add_camera(c)
        sc.render.filepath = c["out"]
        bpy.ops.render.render(write_still=True)
        print(f"[blender] rendered {c['out']} {time.time() - t1:.1f}s", flush=True)
