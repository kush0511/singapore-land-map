"""Ink pass + finishing, from Blender's multilayer EXR (Combined, Depth, Normal, AOV bid / ink).

Lines are found in image space at render resolution (normally 2x the output):
  silhouettes  outline-id change (every building / landmark part / tree has its own id) or a depth jump
  creases      normal change > ~37 deg (box edges; smooth-shaded curves stay clean)
Silhouettes are drawn a little heavier than creases. Planned white models get blue ink.
Then the sea gets the v6 gradient + wave ticks, and the image is downsampled to output size.
"""
from __future__ import annotations

import math

import numpy as np
import OpenEXR
from PIL import Image, ImageDraw
from scipy import ndimage

from kit import palette as PAL

SEA_ID, SHALLOW_ID = 1, 2


def read_exr(path):
    f = OpenEXR.File(str(path))
    ch = {}
    for p in f.parts:
        for k, v in p.channels.items():
            k = k.split(".", 1)[1] if k.startswith("ViewLayer.") else k
            px = v.pixels
            if px.ndim == 3:
                names = "RGBA" if px.shape[2] == 4 else "RGB" if k == "Combined" else "XYZ"
                for i in range(px.shape[2]):
                    ch[f"{k}.{names[i]}"] = px[..., i]
            else:
                ch[k] = px
    return ch


def srgb(lin):
    lin = np.clip(lin, 0, 1)
    return np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(lin, 1 / 2.4) - 0.055)


def hexf(h):
    return np.array(PAL.rgb(h), np.float32)


def edges(ch, mpp_render, crease_cos=0.80, z_k=3.0, ink_px=1.0):
    bid = ch["bid.X"] if "bid.X" in ch else ch["bid.V"] if "bid.V" in ch else ch["bid"]
    Z = ch["Depth.Z"]
    Nx, Ny, Nz = ch["Normal.X"], ch["Normal.Y"], ch["Normal.Z"]
    H, W = bid.shape
    e_id = np.zeros((H, W), bool)
    for ax in (0, 1):
        d = np.abs(np.diff(bid, axis=ax)) > 0.5
        sea_pair = np.isin(np.round(np.take(bid, range(bid.shape[ax] - 1), axis=ax)), [SEA_ID, SHALLOW_ID]) & \
            np.isin(np.round(np.take(bid, range(1, bid.shape[ax]), axis=ax)), [SEA_ID, SHALLOW_ID])
        d &= ~sea_pair
        if ax == 0:
            e_id[:-1] |= d
            e_id[1:] |= d
        else:
            e_id[:, :-1] |= d
            e_id[:, 1:] |= d
    # depth discontinuities (second difference, so planar slopes do not fire)
    thr = z_k * mpp_render
    e_z = np.zeros((H, W), bool)
    lap_x = np.abs(Z[:, 2:] + Z[:, :-2] - 2 * Z[:, 1:-1])
    lap_y = np.abs(Z[2:, :] + Z[:-2, :] - 2 * Z[1:-1, :])
    e_z[:, 1:-1] |= lap_x > thr
    e_z[1:-1, :] |= lap_y > thr
    # creases
    Nn = np.stack([Nx, Ny, Nz], -1)
    Nn /= np.linalg.norm(Nn, axis=-1, keepdims=True) + 1e-6
    e_n = np.zeros((H, W), bool)
    dx = (Nn[:, 1:] * Nn[:, :-1]).sum(-1) < crease_cos
    dy = (Nn[1:] * Nn[:-1]).sum(-1) < crease_cos
    e_n[:, 1:] |= dx
    e_n[1:] |= dy
    # nothing inside the open sea
    sea = np.isin(np.round(bid), [SEA_ID, SHALLOW_ID])
    sea_core = ndimage.binary_erosion(sea, iterations=2)
    e_n &= ~sea_core
    e_z &= ~sea_core
    sil = e_id | e_z
    if ink_px > 1.0:
        sil = ndimage.binary_dilation(sil, iterations=int(round(ink_px - 1)))
    return sil, e_n, sea


def finish(exr_path, out_png, out_jpg=None, down=2, mpp_out=1.0, sea_style=True, waves=150, seed=3, crease=True,
           ink_px=1.0, bg=None, ghost=None, ghost_col="#C9D3C1"):
    """ghost: {outline id: alpha} faces mixed over the sea gradient (the Johor shore fading out)"""
    ch = read_exr(exr_path)
    rgb = srgb(np.stack([ch["Combined.R"], ch["Combined.G"], ch["Combined.B"]], -1))
    H, W = rgb.shape[:2]
    sil, cre, sea = edges(ch, mpp_out / down, ink_px=ink_px)
    if sea_style:
        # v6 sea: vertical gradient, sea id only (shallows keep their colour)
        seam = np.round(ch.get("bid.X", ch.get("bid.V"))) == SEA_ID
        t = np.linspace(0, 1, H)[:, None, None]
        grad = hexf(PAL.SEA) * (1 - t) + hexf(PAL.SEA_DEEP) * t
        rgb = np.where(seam[..., None], np.broadcast_to(grad, rgb.shape), rgb)
        if ghost:
            bb = np.round(ch.get("bid.X", ch.get("bid.V")))
            gfull = np.broadcast_to(grad, rgb.shape)
            gc = hexf(ghost_col)
            for k, al in ghost.items():
                m = bb == int(k)
                if m.any():
                    rgb[m] = gfull[m] * (1 - float(al)) + gc * float(al)
    if bg is not None:
        empty = np.round(ch.get("bid.X", ch.get("bid.V"))) == 0
        rgb[empty] = hexf(bg)
    ink = hexf(PAL.INK)
    blue = hexf(PAL.BLUE_INK)
    a_sil = ndimage.gaussian_filter(sil.astype(np.float32), 0.45)
    a_cre = ndimage.gaussian_filter(cre.astype(np.float32), 0.45) * 0.75 if crease else 0
    a = np.clip(np.maximum(a_sil, a_cre) * 1.15, 0, 0.95)[..., None]
    if "ink_none.X" in ch:
        mf = ndimage.maximum_filter
        none_ = mf(ch["ink_none.X"], size=3) > 0.05
        soft = mf(ch["ink_soft.X"], size=3) > 0.3
        wmap = np.where(none_, 0.0, np.where(soft, 0.45, 1.0)).astype(np.float32)
        a = a * wmap[..., None]
        isblue = (mf(ch["ink_blue.X"], size=3) > 0.3)[..., None]
    else:
        isblue = False
    col = np.where(isblue, blue, ink)
    rgb = rgb * (1 - a) + col * a
    img = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8))
    if sea_style and waves:
        img = draw_waves(img, sea & (np.round(ch.get("bid.X", ch.get("bid.V"))) == SEA_ID), waves * down, seed, down)
    if down != 1:
        img = img.resize((W // down, H // down), Image.LANCZOS)
    img.save(out_png)
    if out_jpg:
        img.save(out_jpg, quality=85)
    return img


def draw_waves(img, seamask, n, seed, scale):
    """little white wave ticks on open sea (v6)"""
    rng = np.random.default_rng(seed)
    H, W = seamask.shape
    er = ndimage.binary_erosion(seamask, iterations=int(18 * scale))
    d = ImageDraw.Draw(img)
    tries = 0
    placed = 0
    while placed < n // scale and tries < n * 20:
        tries += 1
        x, y = int(rng.uniform(0, W)), int(rng.uniform(0, H))
        if not er[y, x]:
            continue
        s = 3.2 * scale
        for dx in (-s, s):
            d.arc([x + dx - s, y - s * 0.6, x + dx + s, y + s * 0.6], 200, 340, fill=(232, 246, 252), width=max(1, int(scale)))
        placed += 1
    return img
