/* Deep-zoom picture map with a year-by-year state.

   One DZI pyramid per era (OpenLayers tile layers in image-pixel space). For a year Y the base layer is the latest
   era at or before Y; the next era is drawn on top, cut out (canvas masks) to everything that has changed by Y: land
   gained year by year, structures opened and removed. Master Plan years switch the base and play the zoning captures.

   Every change animates in two phases: a red hologram of what is coming (the incoming era's own pixels, tinted, inside
   the silhouette), then it materialises (buildings rise, land sweeps out from the old shore, zoning spreads along an
   arrival field, demolitions dissolve to a grey dashed ghost).

   Coordinates: "img px" = full-resolution pyramid pixels (38400 x 21600), x right, y down. OpenLayers uses [x, -y]. */
(function () {
  'use strict';
  const RM = window.matchMedia('(prefers-reduced-motion: reduce)');
  const reduced = () => RM.matches;
  const HOLO = '#FF5E57', HOLO_EDGE = '#FF7B70', INK = '#1E2B3C', SAND = '244,205,130', TEAL = '#0E9C8F', GHOST = '#5E6672';
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = (p) => (p <= 0 ? 0 : p >= 1 ? 1 : p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2);
  const fetchJSON = (u) => fetch(u).then((r) => { if (!r.ok) throw new Error(u + ' ' + r.status); return r.json(); });
  const P1 = 1200, P2 = 1300, RIM = 2000;

  /* ------------------------------------------------------------------ geometry helpers (flat rings) */
  function pathOf(polys) {
    const p = new Path2D();
    (polys || []).forEach((rings) => rings.forEach((r) => {
      if (!r || r.length < 6) return;
      p.moveTo(r[0], r[1]);
      for (let i = 2; i < r.length; i += 2) p.lineTo(r[i], r[i + 1]);
      p.closePath();
    }));
    return p;
  }
  function linesPath(lines) {
    const p = new Path2D();
    (lines || []).forEach((r) => {
      p.moveTo(r[0], r[1]);
      for (let i = 2; i < r.length; i += 2) p.lineTo(r[i], r[i + 1]);
    });
    return p;
  }
  function bboxOf(polys) {
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    (polys || []).forEach((rings) => rings.forEach((r) => {
      for (let i = 0; i < r.length; i += 2) {
        const x = r[i], y = r[i + 1];
        if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
      }
    }));
    return [x0, y0, x1, y1];
  }
  function areaOf(polys) {
    let a = 0;
    (polys || []).forEach((rings) => rings.forEach((r, k) => {
      let s = 0;
      for (let i = 0; i < r.length; i += 2) {
        const j = (i + 2) % r.length;
        s += r[i] * r[j + 1] - r[j] * r[i + 1];
      }
      a += (k ? -1 : 1) * Math.abs(s / 2);
    }));
    return Math.max(0, a);
  }
  function scalePolys(polys, ax, ay, sp, kz) {
    // landmark silhouettes are exported at L4; coarser levels draw landmarks larger in plan (sp) and taller (kz)
    return polys.map((rings) => rings.map((r) => {
      const o = new Array(r.length);
      for (let i = 0; i < r.length; i += 2) {
        o[i] = ax + (r[i] - ax) * sp;
        const dy = r[i + 1] - ay;
        o[i + 1] = ay + dy * (dy < 0 ? kz : sp);
      }
      return o;
    }));
  }

  class LandMap {
    constructor(opts) {
      this.o = opts;
      const man = (this.man = opts.manifest), V = (this.V = opts.views);
      this.base = opts.tilesBase;
      this.chBase = opts.changesBase;
      this.W = man.full_res.w;
      this.H = man.full_res.h;
      this.mpp = man.full_res.m_per_px;
      this.levels = V.projection.levels;
      this.eraList = V.eras.map((e) => e.id);
      this.E = {};
      V.eras.forEach((e) => (this.E[e.id] = e));
      this.years = V.years;
      this.yearIdx = {};
      this.years.forEach((y, i) => (this.yearIdx[y.y] = i));
      this.layers = {};
      this.steps = {};
      this.zcache = {};
      this.fx = [];
      this.frameFns = [];
      this.toggles = null;          // null = follow the zoom band
      this.showChanges = false;
      this.ledgerHover = null;
      this.bandName = null;
      this.focusIds = null;
      this.cmp = null;
      this.flags = [];
      this.maskCanvas = document.createElement('canvas');
      this.holoCanvas = document.createElement('canvas');
      this.holoMask = document.createElement('canvas');
      this.fxCanvas = opts.fxCanvas;

      const extent = [0, -this.H, this.W, 0];
      this.proj = new ol.proj.Projection({ code: 'SG-PICTURE-MAP', units: 'pixels', extent });
      const layers = this.eraList.map((id) => (this.layers[id] = this.makeLayer(id)));
      this.minRes = 0.5;
      this.maxRes = this.W / 200;
      this.view = new ol.View({
        projection: this.proj, extent, showFullExtent: true, constrainOnlyCenter: false,
        center: [this.W / 2, -this.H / 2], resolution: this.W / 1200, minResolution: this.minRes,
        maxResolution: this.maxRes, enableRotation: false, smoothExtentConstraint: true
      });
      const idef = (ol.interaction.defaults && ol.interaction.defaults.defaults) || ol.interaction.defaults;
      this.map = new ol.Map({
        target: opts.target, layers, view: this.view, controls: [], maxTilesLoading: 32,
        interactions: idef({ altShiftDragRotate: false, pinchRotate: false, keyboard: false, shiftDragZoom: true })
      });
      this.map.on('postrender', (ev) => this.onPostRender(ev));
      window.addEventListener('resize', () => this.resizeFx());
      this.resizeFx();
    }

    /* ------------------------------------------------------------------ tiles (DZI, 1 px overlap) */
    makeLayer(id) {
      const f = this.man.format || {}, T = f.tile_size || 512, ov = f.overlap || 0;
      const er = (this.man.eras && this.man.eras[id]) || {};
      const maxZ = er.max_dzi_level || Math.ceil(Math.log2(Math.max(this.W, this.H)));
      const minZ = maxZ - 9;   // DZI level 7: the whole island in ~75 px
      const res = [];
      for (let z = minZ; z <= maxZ; z++) res.push(Math.pow(2, maxZ - z));
      const grid = new ol.tilegrid.TileGrid({ extent: [0, -this.H, this.W, 0], origin: [0, 0], resolutions: res, tileSize: T });
      const tmpl = this.base + (er.dzi ? er.dzi.replace(/\.dzi$/, '_files') : `${id}/${id}_files`);
      const source = new ol.source.TileImage({
        projection: this.proj, tileGrid: grid, transition: reduced() ? 0 : 350, wrapX: false,
        tileUrlFunction: (tc) => (tc ? `${tmpl}/${minZ + tc[0]}/${tc[1]}_${tc[2]}.webp` : undefined),
        tileLoadFunction: (tile, src) => {
          const img = new Image();
          img.decoding = 'async';
          img.onload = () => {
            const tc = tile.getTileCoord();
            const sx = tc[1] > 0 ? ov : 0, sy = tc[2] > 0 ? ov : 0;
            const sw = Math.min(T, img.naturalWidth - sx), sh = Math.min(T, img.naturalHeight - sy);
            const c = document.createElement('canvas');
            c.width = T; c.height = T;
            c.getContext('2d').drawImage(img, sx, sy, sw, sh, 0, 0, sw, sh);
            tile.setImage(c);
          };
          img.onerror = () => tile.setState(3);
          img.src = src;
        }
      });
      const layer = new ol.layer.Tile({ source, preload: 1, visible: false, zIndex: 1, className: `era era-${id}` });
      layer.set('era', id);
      layer.on('postrender', (ev) => this.onLayerPost(id, ev));
      return layer;
    }

    /* ------------------------------------------------------------------ projection & view */
    px(lon, lat) {
      const Q = this.V.projection.lonlat_to_px_quadratic;
      const t = [lon, lat, 1, lon * lon, lon * lat, lat * lat];
      const f = (c) => c.reduce((s, v, i) => s + v * t[i], 0);
      return [f(Q[0]), f(Q[1])];
    }

    metresToPx(m) { return m / this.mpp; }

    frameT(fs) {
      const vs = fs ? fs.viewState : { center: this.view.getCenter(), resolution: this.view.getResolution() };
      const size = fs ? fs.size : this.map.getSize() || [1, 1];
      const s = 1 / vs.resolution;
      return { s, ox: size[0] / 2 - vs.center[0] * s, oy: size[1] / 2 + vs.center[1] * s, w: size[0], h: size[1] };
    }

    /* renderer level (L0-L4) the tiles on screen come from */
    level(res) {
      const r = (res || this.view.getResolution()) / (window.devicePixelRatio || 1);
      return clamp(Math.round(4 - Math.log2(Math.max(r, 1e-6))), 0, 4);
    }

    /* metres per CSS pixel and the semantic zoom band, with hysteresis */
    band() {
      const m = this.view.getResolution() * this.mpp, h = 1.12;
      let b = this.bandName;
      if (!b) b = m >= 20 ? 'island' : m >= 5 ? 'district' : 'local';
      else if (b === 'island' && m < 20 / h) b = m >= 5 ? 'district' : 'local';
      else if (b === 'district' && m >= 20 * h) b = 'island';
      else if (b === 'district' && m < 5 / h) b = 'local';
      else if (b === 'local' && m >= 5 * h) b = m >= 20 ? 'island' : 'district';
      this.bandName = b;
      return b;
    }

    layerToggles() {
      if (this.toggles) return this.toggles;
      return this.band() === 'island' ? { land: true, zoning: true, buildings: false } : { land: true, zoning: true, buildings: true };
    }

    padding() { return (this.o.padding && this.o.padding()) || { l: 0, r: 0, t: 0, b: 0 }; }

    homeRes() {
      const sz = this.map.getSize() || [window.innerWidth, window.innerHeight];
      const cover = Math.min(this.W / sz[0], this.H / sz[1]);
      const contain = Math.max(this.W / sz[0], this.H / sz[1]);
      return sz[0] / sz[1] < 1.2 ? Math.min(contain, (this.W * 0.86) / sz[0]) : cover;
    }

    fitTarget(b) {
      const sz = this.map.getSize() || [window.innerWidth, window.innerHeight];
      const p = this.padding();
      const fw = Math.max(120, sz[0] - p.l - p.r), fh = Math.max(120, sz[1] - p.t - p.b);
      let res = Math.max((b[2] - b[0]) / fw, (b[3] - b[1]) / fh);
      res = clamp(res, this.minRes * 2, this.homeRes());
      const cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2;
      return { center: [cx - ((p.l - p.r) / 2) * res, -cy + ((p.t - p.b) / 2) * res], resolution: res };
    }

    viewState() { return { center: this.view.getCenter().slice(), resolution: this.view.getResolution() }; }

    flyTo(t, dur) {
      const v = this.view;
      v.cancelAnimations();
      if (reduced()) dur = 0;
      if (dur == null) dur = 1300;
      return new Promise((resolve) => {
        if (!dur) { v.setCenter(t.center); v.setResolution(t.resolution); resolve(true); return; }
        const c0 = v.getCenter(), r0 = v.getResolution();
        const sz = this.map.getSize() || [1000, 800];
        const d = Math.hypot(t.center[0] - c0[0], t.center[1] - c0[1]);
        const span = sz[0] * Math.max(r0, t.resolution);
        const done = (ok) => resolve(ok !== false);
        if (d > span * 0.9) {
          const rOut = Math.min(this.homeRes(), Math.max(r0, t.resolution, (d * 1.1) / sz[0]));
          const mid = [(c0[0] + t.center[0]) / 2, (c0[1] + t.center[1]) / 2];
          v.animate({ center: mid, resolution: rOut, duration: dur * 0.5, easing: ol.easing.inAndOut },
            { center: t.center, resolution: t.resolution, duration: dur * 0.65, easing: ol.easing.inAndOut }, done);
        } else {
          v.animate({ center: t.center, resolution: t.resolution, duration: dur, easing: ol.easing.inAndOut }, done);
        }
      });
    }

    panTo(x, y) {
      this.view.cancelAnimations();
      this.view.animate({ center: [x, -y], duration: reduced() ? 0 : 700, easing: ol.easing.inAndOut });
    }

    homeTarget() {
      const sz = this.map.getSize() || [window.innerWidth, window.innerHeight];
      if (sz[0] / sz[1] >= 1.2) return { center: [this.W / 2, -this.H / 2], resolution: this.homeRes() };
      // portrait: fit the island into the free area between the panels
      return this.fitTarget([this.W * 0.03, this.H * 0.22, this.W * 0.97, this.H * 0.8]);
    }
    home(dur) { return this.flyTo(this.homeTarget(), dur); }

    zoomBy(f) {
      const v = this.view;
      v.cancelAnimations();
      v.animate({ resolution: clamp(v.getResolution() / f, this.minRes, this.maxRes), duration: reduced() ? 0 : 280 });
    }

    presetTarget(p) {
      const [x, y] = this.px(p.lon, p.lat);
      const w = this.metresToPx(p.width_m);
      return this.fitTarget([x - w / 2, y - w * 0.28, x + w / 2, y + w * 0.28]);
    }

    storyTarget(ev) {
      let b = ev.bbox;
      if (!b && ev.pin) b = [ev.pin[0] - 300, ev.pin[1] - 300, ev.pin[0] + 300, ev.pin[1] + 300];
      if (!b) return null;
      const minW = this.metresToPx(2600);
      const cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2;
      const hw = Math.max(minW, (b[2] - b[0]) * 1.6) / 2, hh = Math.max(minW * 0.5, (b[3] - b[1]) * 1.6) / 2;
      return this.fitTarget([cx - hw, cy - hh, cx + hw, cy + hh]);
    }

    viewBox(T, margin) {
      T = T || this.lastT || this.frameT();
      const m = margin || 0;
      return [(-T.ox - m) / T.s, (-T.oy - m) / T.s, (T.w - T.ox + m) / T.s, (T.h - T.oy + m) / T.s];
    }

    /* ------------------------------------------------------------------ eras for a year */
    erasFor(Y) {
      let A = this.eraList[0];
      this.eraList.forEach((e) => { if (this.E[e].year <= Y) A = e; });
      const i = this.eraList.indexOf(A);
      return { A, B: this.eraList[i + 1] || null };
    }
    eraYear(e) { return this.E[e].year; }
    isMP(y) { const s = this.years[this.yearIdx[y]]; return !!(s && s.mp && y > this.years[0].y); }
    prevYear(y) { const i = this.yearIdx[y]; return i > 0 ? this.years[i - 1].y : null; }
    nextYear(y) { const i = this.yearIdx[y]; return i < this.years.length - 1 ? this.years[i + 1].y : null; }

    /* the latest Master Plan pair at or before Y (its zoning captures are the current ones) */
    mpPairFor(Y) {
      const ids = this.eraList.filter((e) => this.isMP(this.E[e].year) && this.E[e].year <= Y);
      if (!ids.length) return null;
      const B = ids[ids.length - 1];
      return { A: this.eraList[this.eraList.indexOf(B) - 1], B };
    }

    /* ------------------------------------------------------------------ change data */
    loadIndex() {
      if (!this._index) this._index = fetchJSON(this.chBase + 'index.json');
      return this._index;
    }

    loadStep(A, B) {
      const key = `${A}_${B}`;
      if (this.steps[key]) return this.steps[key];
      this.steps[key] = this.loadIndex().then((ix) => fetchJSON(this.chBase + ix.steps[key].step)).then((s) => {
        const st = { key, A, B, yA: this.eraYear(A), yB: this.eraYear(B), all: [], byId: {}, coast: {} };
        const add = (c) => { st.all.push(c); st.byId[c.kind + ':' + c.id] = c; };
        s.land.forEach((l) => {
          const c = { kind: 'land', id: l.id, y: l.y, ha: l.ha, polys: l.rings, path: pathOf(l.rings), bbox: l.bbox,
            o: l.o, cen: l.c, place: l.place, plan: !!l.plan, name: l.place };
          c.area = areaOf(l.rings);
          let dx = c.cen[0] - c.o[0], dy = c.cen[1] - c.o[1];
          const n = Math.hypot(dx, dy);
          if (n < 1) { dx = 0; dy = -1; } else { dx /= n; dy /= n; }
          c.d = [dx, dy];
          let s0 = Infinity, s1 = -Infinity;
          l.rings.forEach((rr) => rr.forEach((r) => {
            for (let i = 0; i < r.length; i += 2) {
              const v = (r[i] - c.o[0]) * dx + (r[i + 1] - c.o[1]) * dy;
              if (v < s0) s0 = v; if (v > s1) s1 = v;
            }
          }));
          c.s0 = Math.min(s0, 0); c.s1 = s1;
          add(c);
        });
        s.loss.forEach((l, k) => add({ kind: 'loss', id: 'loss' + k, y: l.y, path: pathOf(l.rings), polys: l.rings,
          bbox: bboxOf(l.rings), area: areaOf(l.rings) }));
        Object.keys(s.coast).forEach((y) => (st.coast[y] = linesPath(s.coast[y])));
        const item = (kind, it) => {
          const c = { kind, id: it.id, name: it.name, y: it.y, yr: it.yr, tier: it.tier, polys: it.sil, bbox: it.bbox,
            anchor: it.anchor, plan: !!it.plan, cat: it.cat, paths: {} };
          c.area = areaOf(it.sil);
          add(c);
        };
        s.add.forEach((it) => item('add', it));
        s.rem.forEach((it) => item('rem', it));
        return st;
      });
      return this.steps[key];
    }

    loadPixels(st) {
      if (!st.pixP) {
        st.pixP = this.loadIndex().then((ix) => fetchJSON(this.chBase + ix.steps[st.key].pixels))
          .then((p) => (st.pix = { kind: 'pix', path: pathOf(p.geom) })).catch(() => null);
      }
      return st.pixP;
    }

    loadZoning(A, B) {
      const key = `${A}_${B}`;
      if (this.zcache[key]) return this.zcache[key];
      this.zcache[key] = this.loadIndex().then((ix) => {
        const z = ix.zoning && ix.zoning[key];
        if (!z) return null;
        return fetchJSON(this.chBase + z.file).then((d) => new Promise((resolve) => {
          const img = new Image();
          img.onload = () => {
            const c = document.createElement('canvas');
            c.width = img.naturalWidth; c.height = img.naturalHeight;
            const x = c.getContext('2d');
            x.drawImage(img, 0, 0);
            const px = x.getImageData(0, 0, c.width, c.height).data;
            const aw = c.width;
            const caps = d.captures.map((q) => {
              const [fx, fy, w, h] = q.field_rect;
              const f = new Uint8Array(w * h);
              for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) f[j * w + i] = px[((fy + j) * aw + fx + i) * 4];
              const org = q.field_origin_px || [q.bbox_px[0], q.bbox_px[1]];
              const ha = +q.area_ha;
              return {
                kind: 'zon', id: q.id, from: q.from, to: q.to, ha, y: this.eraYear(B), polys: q.poly_px,
                path: pathOf(q.poly_px), bbox: q.bbox_px, area: areaOf(q.poly_px), flag: q.flag_px || q.seed.point_px,
                seedEdge: q.seed && q.seed.edge_px ? linesPath([q.seed.edge_px]) : null, seedType: q.seed && q.seed.type,
                district: q.district, band: q.band_min, field: f, fw: w, fh: h, org, scale: (d.field && d.field.scale) || 8,
                dur: clamp(2000 * (+q.t_scale || 0.75), 1200, 2500), fromLu: q.from_lu, toLu: q.to_lu, override: q.override || null,
                cen: q.centre_px || q.flag_px,
                name: `${(d.labels || {})[q.from] || q.from} → ${(d.labels || {})[q.to] || q.to}`
              };
            });
            resolve({ key, A, B, meta: d, caps, palette: d.palette || {}, accent: d.palette_accent || d.palette || {},
              labels: d.labels || {}, labelsLong: d.labels_long || {}, plans: d.plans || [], provisional: !!d.provisional });
          };
          img.onerror = () => resolve(null);
          img.src = this.chBase + (d.field && d.field.file);
        }));
      }).catch(() => null);
      return this.zcache[key];
    }

    /* silhouettes drawn at the level on screen */
    silPath(c, lvl) {
      if (c.paths[lvl]) return c.paths[lvl];
      const L = this.levels[lvl] || this.levels[4];
      const L4 = this.levels[4];
      let polys = c.polys, bbox = c.bbox;
      if (lvl < 3 && c.anchor) {
        const sp = Math.max(1, L.landmark_plan_scale_must || 1);
        const kz = Math.max(sp, L.top_dy_full_px_per_m / L4.top_dy_full_px_per_m);
        polys = scalePolys(c.polys, c.anchor[0], c.anchor[1], sp, kz);
        bbox = bboxOf(polys);
      }
      c.paths[lvl] = { path: pathOf(polys), bbox };
      return c.paths[lvl];
    }

    geomOf(c, lvl) {
      if (c.kind === 'add' || c.kind === 'rem') return this.silPath(c, lvl);
      return { path: c.path, bbox: c.bbox };
    }

    /* ------------------------------------------------------------------ state */
    async setYear(Y, opts) {
      opts = opts || {};
      this.finish();
      const { A, B } = this.erasFor(Y);
      this.Y = Y;
      this.A = A;
      this.B = B;
      this.applyLayers();
      this.st = null;
      if (B) {
        const st = await this.loadStep(A, B);
        if (this.Y !== Y) return;
        this.st = st;
        if (this.isMP(this.eraYear(B))) this.loadZoning(A, B);
        if (this.nextYear(Y) === this.eraYear(B)) this.loadPixels(st);
      }
      const mp = this.mpPairFor(Y);
      this.zon = mp ? await this.loadZoning(mp.A, mp.B) : null;
      if (this.Y !== Y) return;
      if (this.showChanges) await this.buildOverlay();
      this.map.render();
      if (this.o.onState) this.o.onState();
    }

    applyLayers() {
      this.eraList.forEach((e) => {
        const l = this.layers[e];
        const on = e === this.A || e === this.B || (this.cmp && this.cmp.era === e);
        l.setVisible(on);
        l.setZIndex(e === this.A ? 1 : e === this.B ? 2 : 5);
      });
      const el = this.map.getTargetElement();
      if (el) el.dataset.base = this.A;
    }

    /* everything that is revealed from era B at the current year (outside a running animation) */
    staticChanges(yMax) {
      if (!this.st) return [];
      return this.st.all.filter((c) => c.y <= yMax && c.y < this.st.yB);
    }

    /* ------------------------------------------------------------------ qualification (semantic zoom) */
    qualifies(c, band, T, tg, focus) {
      const g = this.geomOf(c, this.level());
      const b = g.bbox, s = T.s;
      const hpx = (b[3] - b[1]) * s, apx = (c.area || (b[2] - b[0]) * (b[3] - b[1])) * s * s;
      if (focus) return this.inFocus(c, focus) && (hpx >= 2 || apx >= 4);
      if (c.kind === 'land' || c.kind === 'loss') {
        if (!tg.land || c.kind === 'loss') return false;
        const min = band === 'island' ? 10 : band === 'district' ? 2 : 0.5;
        return apx >= 40 && (c.ha >= min || apx >= 600);
      }
      if (c.kind === 'zon') {
        if (!tg.zoning) return false;
        const min = band === 'island' ? 10 : band === 'district' ? 2 : 0.5;
        return apx >= 40 && (c.ha >= min || apx >= 600);
      }
      if (c.kind === 'add' || c.kind === 'rem') {
        if (!tg.buildings && !(c.tier === 1 && band === 'island')) return false;
        if (hpx < 4) return false;
        if (band === 'local') return true;
        if (band === 'district') return c.tier <= 2 || hpx >= 24;
        return (c.kind === 'add' && c.tier === 1 && hpx >= 10) || hpx >= 24;
      }
      return false;
    }

    inFocus(c, f) {
      if (c.kind === 'add' && f.items.has(c.id)) return true;
      if (c.kind === 'rem' && f.rem.has(c.id)) return true;
      if (c.kind === 'land' && f.boxes.length) {
        return f.boxes.some((b) => !(c.bbox[2] < b[0] || c.bbox[0] > b[2] || c.bbox[3] < b[1] || c.bbox[1] > b[3]));
      }
      return false;
    }

    inView(b, vb) { return !(b[2] < vb[0] || b[0] > vb[2] || b[3] < vb[1] || b[1] > vb[3]); }

    /* changes of year Y (named layers), for the summary card, chevrons and the list */
    async changesOfYear(Y) {
      const out = [];
      const { A, B } = this.erasFor(Y);
      const yA = this.eraYear(A);
      let st = null, zon = null;
      if (Y === yA) {
        const i = this.eraList.indexOf(A);
        if (i > 0) {
          st = await this.loadStep(this.eraList[i - 1], A);
          if (this.isMP(yA)) zon = await this.loadZoning(this.eraList[i - 1], A);
        }
      } else if (B) st = await this.loadStep(A, B);
      if (st) st.all.forEach((c) => { if (c.y === Y && c.kind !== 'loss') out.push(c); });
      if (zon) zon.caps.forEach((c) => out.push(c));
      return out;
    }

    /* ------------------------------------------------------------------ animation of one year step */
    finish() {
      if (this.anim) { const a = this.anim; this.anim = null; if (a.done) a.done(true); }
    }

    skip() { this.finish(); }

    waitTiles(ms) {
      return new Promise((resolve) => {
        let done = false;
        const fin = () => { if (!done) { done = true; this.map.un('rendercomplete', fin); resolve(); } };
        this.map.once('rendercomplete', fin);
        setTimeout(fin, ms);
        this.map.render();
      });
    }

    /* animate from year y0 to the adjacent year y1 (either direction). opts.focus = {items, rem, boxes}: only these
       changes get the hologram treatment (story mode). Resolves when done or skipped. */
    async animateStep(y0, y1, opts) {
      opts = opts || {};
      this.finish();
      const fwd = y1 > y0;
      const yc = fwd ? y1 : y0;                 // the year whose changes play
      const { A, B } = this.erasFor(yc - 1 < this.years[0].y ? yc : this.prevYear(yc));
      // the pair that holds year yc's changes: base A, incoming B (yc in (yA, yB])
      const st = B ? await this.loadStep(A, B) : null;
      if (!st || yc > st.yB || yc <= st.yA) { await this.setYear(y1); return; }
      const mp = yc === st.yB && this.isMP(yc);
      const [zon] = await Promise.all([mp ? this.loadZoning(A, B) : null, yc === st.yB ? this.loadPixels(st) : null]);
      // lay out the layers: base A, B masked by the animation
      this.Y = fwd ? y0 : y1;
      this.A = A; this.B = B; this.st = st;
      this.applyLayers();
      this.map.render();
      await this.waitTiles(fwd ? 700 : 1400);
      const T = this.lastT || this.frameT();
      const band = this.band(), tg = this.layerToggles(), vb = this.viewBox(T, 40);
      const changes = st.all.filter((c) => c.y === yc);
      if (zon) zon.caps.forEach((c) => changes.push(c));
      const focus = opts.focus || null;
      const R = reduced();
      const items = changes.map((c) => {
        const q = this.qualifies(c, band, T, tg, focus) && this.inView(this.geomOf(c, this.level()).bbox, vb);
        return { c, q, d0: 0, dur: c.kind === 'zon' ? c.dur : P2 };
      });
      const qs = items.filter((it) => it.q).sort((a, b) => (b.c.area || 0) - (a.c.area || 0));
      qs.forEach((it, i) => (it.d0 = Math.min(i * 60, it.c.kind === 'zon' ? 700 : 500)));
      qs.forEach((it, i) => (it.ping = i < 14));
      // labels: big land per place, zoning flags (top captures)
      const groups = {};
      qs.filter((it) => it.c.kind === 'land').forEach((it) => {
        const g = groups[it.c.place] || (groups[it.c.place] = { ha: 0, top: it, plan: it.c.plan });
        g.ha += it.c.ha;
        if (it.c.area > g.top.c.area) g.top = it;
      });
      const minLab = band === 'island' ? 15 : band === 'district' ? 4 : 1;
      const labels = Object.keys(groups).filter((k) => groups[k].ha >= minLab).map((k) => ({
        it: groups[k].top, text: groups[k].plan ? `+${Math.round(groups[k].ha)} ha planned · ${k}` : `+${Math.round(groups[k].ha)} ha · ${yc}`
      }));
      const nFlags = band === 'island' ? 5 : band === 'district' ? 6 : 8;
      qs.filter((it) => it.c.kind === 'zon').slice(0, nFlags).forEach((it) => (it.flag = true));
      const zEnd = Math.max(0, ...items.filter((it) => it.c.kind === 'zon').map((it) => P1 + it.d0 + it.dur));
      const nEnd = Math.max(P1 + P2, ...items.filter((it) => it.c.kind !== 'zon').map((it) => P1 + it.d0 + P2));
      const pix = yc === st.yB && st.pix ? { t0: Math.max(nEnd - 600, P1 + 400), t1: Math.max(nEnd, zEnd) + 300 } : null;
      const total = Math.max(nEnd, zEnd, pix ? pix.t1 : 0) + 80;
      const coast = st.coast[String(yc)] || null;
      const anim = { st, fwd, y0, y1, yc, items, labels, pix, total, coast, mp, zon, t0: performance.now() + 30, R,
        spot: qs.length > 0, swap: fwd && yc === st.yB };
      this.anim = anim;
      this.flags = [];
      if (this.o.onState) this.o.onState('anim');
      this.setSpot(anim.spot);
      this.kick(anim.t0 + total + RIM + 100);
      return new Promise((resolve) => {
        const timer = setTimeout(() => done(false), total + 60);
        const done = (skipped) => {
          clearTimeout(timer);
          if (this.anim === anim) this.anim = null;
          this.setSpot(false);
          // rims and labels linger a moment after the change has settled
          if (!skipped && !R) {
            const now = performance.now();
            items.filter((it) => it.q).forEach((it) => this.fx.push({ type: 'rim', c: it.c, t0: now, t1: now + RIM, fwd }));
            labels.forEach((l) => this.fx.push({ type: 'label', x: l.it.c.cen[0], y: l.it.c.cen[1], text: l.text, t0: now - 400, t1: now + RIM + 600 }));
            if (coast && fwd) this.fx.push({ type: 'coast', path: coast, t0: now, t1: now + RIM });
            this.kick(now + RIM + 700);
          }
          this.setYear(y1).then(() => resolve(!skipped));
        };
        anim.done = done;
      });
    }

    /* spotlight: the unchanged map (the base era) is desaturated a little while changes play */
    setSpot(on) {
      const vp = this.map.getViewport();
      vp.querySelectorAll('.era').forEach((el) => el.classList.remove('dim'));
      if (on && !reduced()) {
        const el = vp.querySelector('.era-' + this.A);
        if (el) el.classList.add('dim');
      }
    }

    /* forward time inside the animation (reverse plays the same timeline backwards) */
    animTime(a, now) {
      const t = clamp(now - a.t0, 0, a.total);
      return a.fwd ? t : a.total - t;
    }

    /* reveal progress (0..1) of an animated change at forward time tau */
    revealP(it, tau, R) {
      const l = tau - P1 - it.d0;
      if (l <= 0) return 0;
      if (R) return 1;
      return clamp(l / it.dur, 0, 1);
    }

    /* ------------------------------------------------------------------ frame hooks */
    resizeFx() {
      const c = this.fxCanvas, dpr = window.devicePixelRatio || 1;
      const w = c.clientWidth || window.innerWidth, h = c.clientHeight || window.innerHeight;
      if (c.width !== Math.round(w * dpr) || c.height !== Math.round(h * dpr)) {
        c.width = Math.round(w * dpr);
        c.height = Math.round(h * dpr);
      }
    }

    onFrame(fn) { this.frameFns.push(fn); }

    kick(until) {
      this.animUntil = Math.max(this.animUntil || 0, until);
      if (this.raf) return;
      const tick = () => {
        this.map.render();
        if (performance.now() < this.animUntil || this.fx.length || this.ledgerHover || this.replays) this.raf = requestAnimationFrame(tick);
        else { this.raf = null; this.map.render(); }
      };
      this.raf = requestAnimationFrame(tick);
    }

    onPostRender(ev) {
      const T = this.frameT(ev.frameState);
      this.lastT = T;
      this.drawFx(T);
      this.frameFns.forEach((fn) => fn(T));
    }

    devT(ev) {
      const T = this.frameT(ev.frameState);
      const a = ol.render.getRenderPixel(ev, [T.ox, T.oy]);
      const b = ol.render.getRenderPixel(ev, [T.ox + T.s * 1000, T.oy + T.s * 1000]);
      return { T, sx: (b[0] - a[0]) / 1000, sy: (b[1] - a[1]) / 1000, tx: a[0], ty: a[1] };
    }

    onLayerPost(id, ev) {
      const isB = id === this.B, isA = id === this.A;
      const isCmp = this.cmp && this.cmp.era === id;
      if (!isB && !isA && !isCmp) return;
      const ctx = ev.context, cw = ctx.canvas.width, ch = ctx.canvas.height;
      const D = this.devT(ev);
      const now = performance.now();
      const lvl = this.level(ev.frameState.viewState.resolution);
      if (isCmp && !isA && !isB) {
        // compare: this era only left of the divider
        ctx.save();
        ctx.setTransform(1, 0, 0, 1, 0, 0);
        ctx.globalCompositeOperation = 'destination-in';
        const x = ol.render.getRenderPixel(ev, [this.cmp.x * D.T.w, 0])[0];
        ctx.fillRect(0, 0, x, ch);
        ctx.restore();
        return;
      }
      const holo = this.holoItems(id, now, lvl);
      if (holo.length) this.drawHolo(ctx, D, holo, now, cw, ch, lvl, true);
      if (isB) {
        const mc = this.maskCanvas;
        if (mc.width !== cw || mc.height !== ch) { mc.width = cw; mc.height = ch; }
        const mx = mc.getContext('2d');
        mx.setTransform(1, 0, 0, 1, 0, 0);
        mx.clearRect(0, 0, cw, ch);
        mx.setTransform(D.sx, 0, 0, D.sy, D.tx, D.ty);
        mx.fillStyle = '#000';
        mx.strokeStyle = '#000';
        this.drawReveal(mx, D, now, lvl);
        if (this.cmp && this.cmp.era === this.A) {
          // compare with the base era: hide the reveals left of the divider
          mx.setTransform(1, 0, 0, 1, 0, 0);
          mx.globalCompositeOperation = 'destination-out';
          const x = ol.render.getRenderPixel(ev, [this.cmp.x * D.T.w, 0])[0];
          mx.fillRect(0, 0, x, ch);
          mx.globalCompositeOperation = 'source-over';
        }
        ctx.save();
        ctx.setTransform(1, 0, 0, 1, 0, 0);
        ctx.globalCompositeOperation = 'destination-in';
        ctx.drawImage(mc, 0, 0);
        ctx.restore();
      }
      if (holo.length) this.drawHolo(ctx, D, holo, now, cw, ch, lvl, false);
    }

    /* the B-era mask: static reveals + the running animation */
    drawReveal(mx, D, now, lvl) {
      const feather = Math.max(1.5 / D.sx, Math.pow(2, 4 - lvl) * 2);
      mx.lineWidth = feather;
      mx.lineJoin = 'round';
      const a = this.anim;
      const yStatic = a ? a.yc - 1 : this.Y;
      const fillC = (c, alpha) => {
        const g = this.geomOf(c, lvl);
        mx.globalAlpha = alpha;
        mx.fill(g.path);
        mx.stroke(g.path);
        mx.globalAlpha = 1;
      };
      if (this.st && (!a || a.st === this.st)) this.staticChanges(yStatic).forEach((c) => fillC(c, 1));
      if (!a) return;
      const tau = this.animTime(a, now);
      a.items.forEach((it) => {
        const c = it.c;
        const p = this.revealP(it, tau, a.R);
        if (p <= 0) return;
        const g = this.geomOf(c, lvl);
        if (!it.q || p >= 1 || c.kind === 'loss' || c.kind === 'rem') { fillC(c, it.q || p >= 1 ? (c.kind === 'rem' ? ease(p) : 1) : ease(p)); return; }
        mx.save();
        if (c.kind === 'land') {
          const s = c.s0 + ease(p) * (c.s1 - c.s0);
          mx.clip(this.halfPlane(c, s, true));
          mx.fill(g.path); mx.stroke(g.path);
        } else if (c.kind === 'add') {
          const b = g.bbox, yy = b[3] - ease(p) * (b[3] - b[1]);
          mx.clip(g.path);
          mx.fillRect(b[0] - 50, yy, b[2] - b[0] + 100, b[3] - yy + 50);
          mx.restore();
          mx.save();
          mx.beginPath(); mx.rect(b[0] - 50, yy, b[2] - b[0] + 100, b[3] - yy + 50); mx.clip();
          mx.stroke(g.path);
        } else if (c.kind === 'zon') {
          mx.clip(c.path);
          this.drawField(mx, c, p, 'mask');
          mx.stroke(c.path);
        }
        mx.restore();
      });
      if (a.pix && a.st.pix) {
        const p = a.R ? (tau >= a.pix.t0 ? 1 : 0) : clamp((tau - a.pix.t0) / (a.pix.t1 - a.pix.t0), 0, 1);
        if (p > 0) {
          mx.globalAlpha = ease(p);
          mx.fill(a.st.pix.path);
          mx.stroke(a.st.pix.path);
          mx.globalAlpha = 1;
        }
      }
    }

    halfPlane(c, s, keepBelow) {
      const B = 1e6, [ox, oy] = c.o, [dx, dy] = c.d, nx = -dy, ny = dx;
      const a = keepBelow ? -B : B;
      const p = new Path2D();
      const P = (u, v) => [ox + dx * u + nx * v, oy + dy * u + ny * v];
      [P(s, -B), P(s, B), P(a, B), P(a, -B)].forEach((q, i) => (i ? p.lineTo(q[0], q[1]) : p.moveTo(q[0], q[1])));
      p.closePath();
      return p;
    }

    /* zoning arrival field -> small canvas (mask alpha, or the overlay: front band + wash in the new class colour) */
    drawField(ctx, c, p, mode) {
      const w = c.fw, h = c.fh;
      if (!c._cv) {
        c._cv = document.createElement('canvas'); c._cv.width = w; c._cv.height = h;
        c._ov = document.createElement('canvas'); c._ov.width = w; c._ov.height = h;
      }
      const stamp = Math.round(p * 1000);
      if (c._stamp !== stamp) {
        c._stamp = stamp;
        const m = c._cv.getContext('2d').createImageData(w, h);
        const o = c._ov.getContext('2d').createImageData(w, h);
        const col = this.hex(this.zonAccent(c.to)), wash = this.hex(this.zonColor(c.to));
        const t = p * 1.04, edge = 0.035, washW = 0.25;
        const f = c.field;
        for (let k = 0, n = w * h; k < n; k++) {
          const v = f[k];
          if (v === 255) continue;
          const a = v / 254;
          const q = k * 4;
          const al = clamp((t - a) / edge + 0.5, 0, 1);
          m.data[q + 3] = Math.round(al * 255);
          const dt = t - a;
          if (dt > -edge && dt < edge * 1.2 && p < 1) {
            o.data[q] = Math.min(255, col[0] + 70); o.data[q + 1] = Math.min(255, col[1] + 70); o.data[q + 2] = Math.min(255, col[2] + 70);
            o.data[q + 3] = Math.round(255 * (1 - Math.abs(dt) / (edge * 1.2)));
          } else if (dt >= 0 && dt < washW) {
            o.data[q] = wash[0]; o.data[q + 1] = wash[1]; o.data[q + 2] = wash[2];
            o.data[q + 3] = Math.round(150 * (1 - dt / washW));
          }
        }
        c._cv.getContext('2d').putImageData(m, 0, 0);
        c._ov.getContext('2d').putImageData(o, 0, 0);
      }
      const sc = c.scale;
      ctx.imageSmoothingEnabled = true;
      ctx.drawImage(mode === 'mask' ? c._cv : c._ov, c.org[0], c.org[1], w * sc, h * sc);
    }

    hex(h) {
      const m = /^#?([0-9a-f]{6})$/i.exec(h || '');
      const v = m ? parseInt(m[1], 16) : 0x888888;
      return [(v >> 16) & 255, (v >> 8) & 255, v & 255];
    }
    zonColor(k) { const z = this.zonMeta(); return (z && z.palette[k]) || '#cccccc'; }
    zonAccent(k) { const z = this.zonMeta(); return (z && (z.accent[k] || z.palette[k])) || '#888888'; }
    zonLabel(k) { const z = this.zonMeta(); return (z && z.labels[k]) || k; }
    zonMeta() { return (this.anim && this.anim.zon) || this.zon || this._anyZon || null; }

    /* hologram items to draw on era layer `id` this frame */
    holoItems(id, now, lvl) {
      const out = [];
      const a = this.anim;
      if (a && !a.R) {
        const tau = this.animTime(a, now);
        a.items.forEach((it) => {
          if (!it.q) return;
          const c = it.c;
          const onB = c.kind === 'add' && id === this.B;
          const onA = c.kind === 'rem' && id === this.A;
          if (!onB && !onA) return;
          const l = tau - it.d0;
          if (l < 0) return;
          const fadeIn = clamp(l / 220, 0, 1);
          if (c.kind === 'add') {
            const p = this.revealP(it, tau, false);
            if (p >= 1) return;
            out.push({ c, alpha: fadeIn, cut: p > 0 ? ease(p) : 0 });
          } else {
            const p = this.revealP(it, tau, false);
            if (p >= 1) return;
            out.push({ c, alpha: fadeIn * (1 - ease(p)), cut: 0 });
          }
        });
      }
      (this.replays || []).forEach((r) => {
        if (r.layer !== id) return;
        const l = now - r.t0;
        if (l < 0 || l > r.dur) return;
        out.push({ c: r.c, alpha: Math.min(1, l / 200, (r.dur - l) / 300), cut: 0 });
      });
      return out;
    }

    /* tinted copy of this layer's own pixels inside the holo silhouettes. pre = true: capture (before masking) */
    drawHolo(ctx, D, items, now, cw, ch, lvl, pre) {
      if (pre) {
        // bbox (device px) of all silhouettes
        let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
        items.forEach((h) => {
          const b = this.geomOf(h.c, lvl).bbox;
          x0 = Math.min(x0, b[0] * D.sx + D.tx); y0 = Math.min(y0, b[1] * D.sy + D.ty);
          x1 = Math.max(x1, b[2] * D.sx + D.tx); y1 = Math.max(y1, b[3] * D.sy + D.ty);
        });
        x0 = Math.max(0, Math.floor(x0) - 4); y0 = Math.max(0, Math.floor(y0) - 4);
        x1 = Math.min(cw, Math.ceil(x1) + 4); y1 = Math.min(ch, Math.ceil(y1) + 4);
        this._hb = null;
        if (x1 - x0 < 2 || y1 - y0 < 2) return;
        const w = x1 - x0, h = y1 - y0;
        const hc = this.holoCanvas, hm = this.holoMask;
        if (hc.width < w || hc.height < h) { hc.width = Math.max(w, hc.width); hc.height = Math.max(h, hc.height); }
        if (hm.width !== hc.width || hm.height !== hc.height) { hm.width = hc.width; hm.height = hc.height; }
        const hx = hc.getContext('2d');
        hx.setTransform(1, 0, 0, 1, 0, 0);
        hx.globalCompositeOperation = 'source-over';
        hx.clearRect(0, 0, hc.width, hc.height);
        hx.drawImage(ctx.canvas, x0, y0, w, h, 0, 0, w, h);
        hx.globalCompositeOperation = 'color';
        hx.fillStyle = HOLO;
        hx.fillRect(0, 0, w, h);
        hx.globalCompositeOperation = 'screen';
        hx.fillStyle = 'rgba(255,94,87,0.38)';
        hx.fillRect(0, 0, w, h);
        // scanlines
        hx.globalCompositeOperation = 'destination-out';
        const dpr = window.devicePixelRatio || 1, gap = 3 * dpr, off = ((now / 60) % gap);
        hx.fillStyle = 'rgba(0,0,0,0.42)';
        for (let y = -gap + off - (y0 % gap); y < h; y += gap) hx.fillRect(0, y, w, Math.max(1, dpr * 0.9));
        // silhouette mask with per-item alpha and the rising cut
        const mx = hm.getContext('2d');
        mx.setTransform(1, 0, 0, 1, 0, 0);
        mx.clearRect(0, 0, hm.width, hm.height);
        mx.setTransform(D.sx, 0, 0, D.sy, D.tx - x0, D.ty - y0);
        items.forEach((it) => {
          const g = this.geomOf(it.c, lvl);
          mx.save();
          mx.globalAlpha = clamp(it.alpha, 0, 1);
          if (it.cut > 0) {
            const b = g.bbox, yy = b[3] - it.cut * (b[3] - b[1]);
            mx.beginPath(); mx.rect(b[0] - 50, b[1] - 50, b[2] - b[0] + 100, yy - b[1] + 50); mx.clip();
          }
          mx.fillStyle = '#000';
          mx.fill(g.path);
          mx.restore();
        });
        hx.globalCompositeOperation = 'destination-in';
        hx.setTransform(1, 0, 0, 1, 0, 0);
        hx.drawImage(hm, 0, 0);
        this._hb = [x0, y0, w, h];
        return;
      }
      if (!this._hb) return;
      const [x0, y0, w, h] = this._hb;
      const flick = reduced() ? 1 : 0.975 + 0.025 * Math.sin(now / 47) * Math.sin(now / 131);
      ctx.save();
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.globalAlpha = 0.9 * flick;
      ctx.drawImage(this.holoCanvas, 0, 0, w, h, x0, y0, w, h);
      ctx.restore();
      this._hb = null;
    }

    /* ------------------------------------------------------------------ effects overlay (fx canvas) */
    drawFx(T) {
      const c = this.fxCanvas, ctx = c.getContext('2d'), dpr = window.devicePixelRatio || 1;
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.clearRect(0, 0, c.width, c.height);
      const now = performance.now();
      const S = T.s;
      const lvl = this.level();
      ctx.setTransform(dpr * S, 0, 0, dpr * S, dpr * T.ox, dpr * T.oy);
      const px = (v) => v / S;
      if (this.showChanges && this.overlay && !this.anim) this.drawOverlay(ctx, px, lvl);
      if (this.ledgerHover) this.drawLedgerHover(ctx, px, now, T);
      const a = this.anim;
      const flags = [];
      if (a) this.drawAnimFx(ctx, px, a, now, lvl, flags);
      // lingering effects
      this.fx = this.fx.filter((f) => now < f.t1);
      this.fx.forEach((f) => {
        if (now < f.t0) return;
        const p = clamp((now - f.t0) / (f.t1 - f.t0), 0, 1);
        ctx.save();
        if (f.type === 'rim') {
          const g = this.geomOf(f.c, lvl);
          ctx.globalAlpha = 0.55 * (1 - p);
          ctx.lineWidth = px(2);
          ctx.lineJoin = 'round';
          if (f.c.kind === 'rem') { ctx.setLineDash([px(4), px(3)]); ctx.strokeStyle = GHOST; }
          else if (f.c.kind === 'zon') { ctx.setLineDash([px(1), px(3.5)]); ctx.lineCap = 'round'; ctx.strokeStyle = this.zonAccent(f.c.to); }
          else ctx.strokeStyle = HOLO_EDGE;
          ctx.stroke(g.path);
        } else if (f.type === 'label') {
          const al = p < 0.1 ? p / 0.1 : p > 0.8 ? (1 - p) / 0.2 : 1;
          this.drawLabel(ctx, px, f.x, f.y, f.text, al);
        } else if (f.type === 'coast') {
          ctx.globalAlpha = 0.85 * (1 - p);
          this.strokeGhost(ctx, px, f.path);
        } else if (f.type === 'ping') {
          this.drawPing(ctx, px, f.x, f.y, now - f.t0, f.color);
        } else if (f.type === 'glow') {
          const al = Math.min(1, (now - f.t0) / 250, (f.t1 - now) / 500);
          ctx.globalAlpha = clamp(al, 0, 1);
          this.glowStroke(ctx, px, f.path, f.color || HOLO_EDGE, 2.2);
        }
        ctx.restore();
      });
      this.flags = flags;
    }

    strokeGhost(ctx, px, path) {
      ctx.lineJoin = 'round';
      ctx.lineWidth = px(3.6);
      ctx.strokeStyle = 'rgba(255,255,255,.6)';
      ctx.setLineDash([]);
      ctx.stroke(path);
      ctx.lineWidth = px(1.8);
      ctx.setLineDash([px(6), px(4)]);
      ctx.strokeStyle = INK;
      ctx.stroke(path);
      ctx.setLineDash([]);
    }

    glowStroke(ctx, px, path, col, w) {
      ctx.save();
      ctx.lineJoin = 'round';
      ctx.shadowColor = col;
      ctx.shadowBlur = 10;
      ctx.strokeStyle = col;
      ctx.lineWidth = px(w);
      ctx.stroke(path);
      ctx.restore();
    }

    drawPing(ctx, px, x, y, l, col) {
      // two expanding rings, 40 -> 110 px across
      for (let k = 0; k < 2; k++) {
        const q = (l - k * 260) / 950;
        if (q <= 0 || q >= 1) continue;
        ctx.save();
        ctx.globalAlpha = (1 - q) * 0.95;
        ctx.strokeStyle = col || HOLO;
        ctx.lineWidth = px(3 - 1.5 * q);
        ctx.beginPath();
        ctx.arc(x, y, px(20 + 35 * ease(q)), 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();
      }
    }

    gridPattern(ctx, px) {
      if (!this._grid) {
        const g = document.createElement('canvas');
        g.width = g.height = 8;
        const x = g.getContext('2d');
        x.fillStyle = 'rgba(255,94,87,0.34)';
        x.fillRect(0, 0, 8, 8);
        x.fillStyle = 'rgba(255,123,112,0.85)';
        x.fillRect(0, 0, 8, 1);
        x.fillRect(0, 0, 1, 8);
        this._grid = g;
      }
      const pat = ctx.createPattern(this._grid, 'repeat');
      if (pat.setTransform) pat.setTransform(new DOMMatrix().scale(px(1)));
      return pat;
    }

    drawAnimFx(ctx, px, a, now, lvl, flags) {
      const tau = this.animTime(a, now);
      const R = a.R;
      if (a.coast && (a.fwd ? tau > 0 : tau < a.total)) {
        ctx.save();
        ctx.globalAlpha = 0.9;
        this.strokeGhost(ctx, px, a.coast);
        ctx.restore();
      }
      a.items.forEach((it) => {
        if (!it.q) return;
        const c = it.c, l = tau - it.d0;
        if (l < 0) return;
        const g = this.geomOf(c, lvl);
        const p = this.revealP(it, tau, R);
        const b = g.bbox, cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2;
        ctx.save();
        // ping at the start of phase 1 (forward only)
        if (it.ping && a.fwd && !R && l < 1300) this.drawPing(ctx, px, cx, cy, l, c.kind === 'zon' ? this.zonAccent(c.to) : HOLO);
        if (c.kind === 'land') {
          if (p < 1) {
            ctx.save();
            if (p > 0) ctx.clip(this.halfPlane(c, c.s0 + ease(p) * (c.s1 - c.s0), false));
            ctx.fillStyle = this.gridPattern(ctx, px);
            ctx.globalAlpha = Math.min(1, l / 250);
            ctx.fill(g.path);
            ctx.restore();
            ctx.globalAlpha = Math.min(1, l / 250) * (1 - p);
            this.glowStroke(ctx, px, g.path, HOLO_EDGE, 2);
          }
          if (p > 0 && !R) {
            // sand flash on the newly swept part
            const fl = Math.sin(Math.PI * Math.min(1, p * 1.1));
            ctx.save();
            ctx.clip(this.halfPlane(c, c.s0 + ease(p) * (c.s1 - c.s0), true));
            ctx.fillStyle = `rgba(${SAND},${0.75 * fl})`;
            ctx.fill(g.path);
            ctx.restore();
          }
        } else if (c.kind === 'add') {
          if (p < 1) {
            ctx.globalAlpha = Math.min(1, l / 250) * (p > 0 ? 0.7 : 1);
            this.glowStroke(ctx, px, g.path, HOLO_EDGE, 1.6);
          }
          if (p > 0 && p < 1 && !R) {
            const yy = b[3] - ease(p) * (b[3] - b[1]);
            ctx.save();
            ctx.beginPath();
            ctx.rect(b[0] - px(4), yy - px(6), b[2] - b[0] + px(8), px(12));
            ctx.clip();
            ctx.lineWidth = px(5);
            ctx.strokeStyle = 'rgba(0,0,0,0)';
            ctx.globalAlpha = 1;
            ctx.clip(g.path);
            ctx.shadowColor = '#FFFFFF';
            ctx.shadowBlur = 8;
            ctx.strokeStyle = '#FFF1EE';
            ctx.lineWidth = px(2);
            ctx.beginPath();
            ctx.moveTo(b[0] - px(3), yy);
            ctx.lineTo(b[2] + px(3), yy);
            ctx.stroke();
            ctx.restore();
          }
          if (R && p < 1) { ctx.globalAlpha = 1; this.glowStroke(ctx, px, g.path, HOLO, 2.4); }
        } else if (c.kind === 'rem') {
          if (p < 1) {
            ctx.globalAlpha = Math.min(1, l / 250) * (1 - p);
            this.glowStroke(ctx, px, g.path, HOLO_EDGE, 1.6);
          }
          if (p > 0) {
            ctx.globalAlpha = 0.95;
            ctx.lineWidth = px(1.8);
            ctx.setLineDash([px(4), px(3)]);
            ctx.strokeStyle = GHOST;
            ctx.stroke(g.path);
          }
        } else if (c.kind === 'zon') {
          const fin = Math.min(1, l / 250);
          if (p < 1) {
            ctx.globalAlpha = fin * (p > 0 ? 0.8 : 1);
            ctx.lineCap = 'round';
            ctx.setLineDash([px(1), px(4)]);
            ctx.shadowColor = HOLO_EDGE;
            ctx.shadowBlur = 8;
            ctx.strokeStyle = HOLO;
            ctx.lineWidth = px(2.6);
            ctx.stroke(c.path);
            ctx.setLineDash([]);
            ctx.shadowBlur = 0;
            if (c.seedEdge && p <= 0) {
              ctx.globalAlpha = fin;
              ctx.strokeStyle = this.zonAccent(c.to);
              ctx.lineWidth = px(3);
              ctx.stroke(c.seedEdge);
            }
          }
          if (p > 0 && p < 1 && !R) {
            ctx.save();
            ctx.globalAlpha = 1;
            ctx.clip(c.path);
            this.drawField(ctx, c, p, 'overlay');
            ctx.restore();
          }
          if (it.flag) flags.push({ c, x: c.flag[0], y: c.flag[1], a: fin });
        }
        ctx.restore();
      });
    }

    drawLabel(ctx, px, x, y, text, a) {
      ctx.save();
      ctx.globalAlpha = clamp(a, 0, 1);
      ctx.font = `800 ${px(12.5)}px "Bricolage Grotesque", system-ui, sans-serif`;
      const w = ctx.measureText(text).width + px(14), h = px(22);
      ctx.fillStyle = INK;
      ctx.beginPath();
      ctx.roundRect ? ctx.roundRect(x - w / 2, y - h / 2, w, h, px(8)) : ctx.rect(x - w / 2, y - h / 2, w, h);
      ctx.fill();
      ctx.fillStyle = '#FFE7B0';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(text, x, y + px(0.5));
      ctx.restore();
    }

    /* ------------------------------------------------------------------ hover / replay / story glows */
    replay(c) {
      const now = performance.now();
      const b = this.geomOf(c, this.level()).bbox;
      const cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2;
      this.fx.push({ type: 'ping', x: cx, y: cy, t0: now, t1: now + 1300, color: c.kind === 'zon' ? this.zonAccent(c.to) : HOLO });
      if (c.kind === 'add') {
        const layer = c.y <= this.Y && this.st && this.st.all.includes(c) ? this.B : this.A;
        this.replays = (this.replays || []).filter((r) => now - r.t0 < r.dur).concat([{ c, layer, t0: now, dur: 1400 }]);
        this.fx.push({ type: 'glow', path: this.geomOf(c, this.level()).path, t0: now, t1: now + 1400 });
        setTimeout(() => { this.replays = (this.replays || []).filter((r) => performance.now() - r.t0 < r.dur); }, 1500);
      } else if (c.kind === 'rem') {
        this.fx.push({ type: 'rim', c, t0: now, t1: now + 1800 });
      } else if (c.kind === 'zon') {
        this.fx.push({ type: 'glow', path: c.path, t0: now, t1: now + 1400, color: this.zonAccent(c.to) });
      } else {
        this.fx.push({ type: 'glow', path: c.path, t0: now, t1: now + 1400 });
      }
      this.kick(now + 1500);
    }

    glowEvent(geom) {
      // story highlight for geometry that does not change this year (an existing landmark, a patch)
      const now = performance.now(), lvl = this.level();
      (geom.items || []).concat(geom.rem || []).forEach((it) => {
        const c = { kind: 'add', polys: it.sil, anchor: it.anchor, bbox: it.bbox, paths: {} };
        const g = this.silPath(c, lvl);
        const b = g.bbox;
        this.fx.push({ type: 'glow', path: g.path, t0: now, t1: now + 3200 });
        this.fx.push({ type: 'ping', x: (b[0] + b[2]) / 2, y: (b[1] + b[3]) / 2, t0: now, t1: now + 1300 });
      });
      (geom.patches || []).forEach((pt) => {
        this.fx.push({ type: 'glow', path: pathOf(pt.rings), t0: now, t1: now + 3200 });
      });
      this.kick(now + 3300);
    }

    pingAt(x, y) {
      const now = performance.now();
      this.fx.push({ type: 'ping', x, y, t0: now, t1: now + 1300 });
      this.kick(now + 1400);
    }

    /* ------------------------------------------------------------------ Show changes (static) + ledger */
    async setShowChanges(on) {
      this.showChanges = on;
      if (on) await this.buildOverlay();
      this.map.render();
    }

    async buildOverlay() {
      const Y = this.Y;
      const { A, B } = this.erasFor(Y);
      let st = null, y0 = null;
      if (Y > this.eraYear(A) && B) { st = await this.loadStep(A, B); y0 = this.eraYear(A); }
      else {
        const i = this.eraList.indexOf(A);
        if (i > 0) { st = await this.loadStep(this.eraList[i - 1], A); y0 = this.eraYear(this.eraList[i - 1]); }
      }
      const mp = this.mpPairFor(Y);
      const zon = mp ? await this.loadZoning(mp.A, mp.B) : null;
      if (zon) this._anyZon = zon;
      if (Y !== this.Y) return;
      this.overlay = {
        Y, y0, zon,
        land: st ? st.all.filter((c) => c.kind === 'land' && c.y > y0 && c.y <= Y) : [],
        add: st ? st.all.filter((c) => c.kind === 'add' && c.y > y0 && c.y <= Y) : [],
        rem: st ? st.all.filter((c) => c.kind === 'rem' && c.y > y0 && c.y <= Y) : []
      };
    }

    hatch(col) {
      this._hatches = this._hatches || {};
      if (!this._hatches[col]) {
        const c = document.createElement('canvas');
        c.width = c.height = 10;
        const x = c.getContext('2d');
        x.strokeStyle = col;
        x.globalAlpha = 0.9;
        x.lineWidth = 2;
        x.beginPath();
        x.moveTo(-2, 12); x.lineTo(12, -2);
        x.moveTo(-2, 2); x.lineTo(2, -2);
        x.moveTo(8, 12); x.lineTo(12, 8);
        x.stroke();
        this._hatches[col] = c;
      }
      return this._hatches[col];
    }

    drawOverlay(ctx, px, lvl) {
      const o = this.overlay, tg = this.layerToggles();
      const pat = (col) => {
        const p = ctx.createPattern(this.hatch(col), 'repeat');
        if (p.setTransform) p.setTransform(new DOMMatrix().scale(px(1)));
        return p;
      };
      ctx.save();
      if (o.zon && tg.zoning) {
        const band = this.band();
        const min = band === 'island' ? 10 : band === 'district' ? 2 : 0.5;
        o.zon.caps.forEach((c) => {
          if (c.ha < min) return;
          ctx.globalAlpha = 0.5;
          ctx.fillStyle = pat(this.zonAccent(c.to));
          ctx.fill(c.path);
          ctx.globalAlpha = 1;
          ctx.lineWidth = px(2.2);
          ctx.setLineDash([px(0.5), px(3.6)]);
          ctx.lineCap = 'round';
          ctx.strokeStyle = this.zonAccent(c.from);
          ctx.stroke(c.path);
        });
        ctx.setLineDash([]);
      }
      if (tg.land) {
        o.land.forEach((c) => {
          ctx.globalAlpha = 0.85;
          ctx.fillStyle = pat('rgba(160,110,30,0.9)');
          ctx.fill(c.path);
          ctx.globalAlpha = 1;
          ctx.lineWidth = px(1.4);
          ctx.strokeStyle = '#A9741F';
          ctx.stroke(c.path);
        });
      }
      if (tg.buildings) {
        o.add.forEach((c) => {
          ctx.lineWidth = px(2.2);
          ctx.strokeStyle = TEAL;
          ctx.stroke(this.geomOf(c, lvl).path);
        });
        o.rem.forEach((c) => {
          ctx.lineWidth = px(2);
          ctx.setLineDash([px(4), px(3)]);
          ctx.strokeStyle = GHOST;
          ctx.stroke(this.geomOf(c, lvl).path);
          ctx.setLineDash([]);
        });
      }
      ctx.restore();
    }

    /* the biggest zoning transitions in view, for the key's ledger */
    ledger(n) {
      const z = (this.anim && this.anim.zon) || this.zon;
      if (!z) return null;
      const vb = this.viewBox();
      const agg = {};
      z.caps.forEach((c) => {
        if (!this.inView(c.bbox, vb)) return;
        const k = c.from + '>' + c.to;
        const q = agg[k] || (agg[k] = { from: c.from, to: c.to, ha: 0, count: 0 });
        q.ha += c.ha;
        q.count++;
      });
      const rows = Object.values(agg).sort((a, b) => b.ha - a.ha).slice(0, n || 7);
      return { title: `Zoning ${z.A} → ${z.B}`, A: z.A, B: z.B, rows, z, provisional: z.provisional };
    }

    setLedgerHover(h) {
      this.ledgerHover = h;
      if (h) this.kick(performance.now() + 100); else this.map.render();
    }

    drawLedgerHover(ctx, px, now, T) {
      const z = (this.anim && this.anim.zon) || this.zon, h = this.ledgerHover;
      if (!z) return;
      const sel = z.caps.filter((c) => c.from === h.from && c.to === h.to);
      ctx.save();
      // dim everything else
      ctx.save();
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.fillStyle = 'rgba(30,43,60,0.28)';
      ctx.fillRect(0, 0, ctx.canvas.width, ctx.canvas.height);
      ctx.restore();
      ctx.globalCompositeOperation = 'destination-out';
      sel.forEach((c) => { ctx.fill(c.path); ctx.lineWidth = px(6); ctx.stroke(c.path); });
      ctx.globalCompositeOperation = 'source-over';
      const pulse = 0.55 + 0.45 * Math.sin(now / 180);
      sel.forEach((c) => {
        ctx.globalAlpha = 0.35 * pulse;
        ctx.fillStyle = this.zonAccent(c.to);
        ctx.fill(c.path);
        ctx.globalAlpha = 1;
        this.glowStroke(ctx, px, c.path, this.zonAccent(c.to), 2.4);
      });
      ctx.restore();
    }

    /* ------------------------------------------------------------------ compare divider */
    setCompare(on, xFrac) {
      if (!on) { this.cmp = null; this.applyLayers(); this.map.render(); return; }
      const yA = this.eraYear(this.A);
      // compare with the base era (when the year is between eras), else with the previous era
      const era = this.Y > yA ? this.A : this.eraList[this.eraList.indexOf(this.A) - 1];
      if (!era) { this.cmp = null; this.applyLayers(); return; }
      this.cmp = { era, x: xFrac };
      this.applyLayers();
      this.map.render();
    }
    compareEra() { return this.cmp && this.cmp.era; }
  }

  window.LandMap = LandMap;
})();
