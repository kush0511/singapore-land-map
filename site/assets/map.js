/* Deep-zoom picture map: one image pyramid per era (OpenLayers tile layers in image-pixel space), camera moves,
   polygon-masked era transitions, event highlights and the 'Show changes' overlay.
   Coordinates: "img px" = full-resolution pyramid pixels, x right, y down. OpenLayers map coords are [x, -y]. */
(function () {
  'use strict';
  const RM = window.matchMedia('(prefers-reduced-motion: reduce)');
  const reduced = () => RM.matches;
  const ACC = '#E4572E', INK = '#1E2B3C', SAND = '244,205,130', TEAL = '#0E9C8F', RED = '#D64545';
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = (p) => (p <= 0 ? 0 : p >= 1 ? 1 : p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2);
  const prog = (now, t0, dur) => (dur <= 0 ? (now >= t0 ? 1 : 0) : clamp((now - t0) / dur, 0, 1));
  const fetchJSON = (u) => fetch(u).then((r) => { if (!r.ok) throw new Error(u + ' ' + r.status); return r.json(); });

  class LandMap {
    constructor(opts) {
      this.o = opts;
      const man = (this.man = opts.manifest);
      this.base = opts.tilesBase;
      this.changesBase = opts.changesBase;
      this.eraList = man.eras.map((e) => e.id);
      this.E = {};
      man.eras.forEach((e) => (this.E[e.id] = e));
      const e0 = man.eras[0];
      this.W = e0.width;
      this.H = e0.height;
      this.T = man.tile_size || 512;
      this.layers = {};
      this.masks = {};
      this.fx = [];
      this.frameFns = [];
      this.seq = 0;
      this.era = null;
      this.showChanges = false;
      this.cache = {};
      this.pathCache = new Map();
      this.maskCanvas = document.createElement('canvas');
      this.fxCanvas = opts.fxCanvas;

      const extent = [0, -this.H, this.W, 0];
      this.proj = new ol.proj.Projection({ code: 'SG-PICTURE-MAP', units: 'pixels', extent });
      const layers = [];
      man.eras.forEach((e) => {
        const ls = this.makeLayers(e);
        this.layers[e.id] = ls;
        ls.forEach((l) => layers.push(l));
      });
      this.minRes = opts.minResolution || 0.5;
      this.view = new ol.View({
        projection: this.proj, extent, showFullExtent: true, constrainOnlyCenter: false,
        center: [this.W / 2, -this.H / 2], resolution: this.W / 1200, minResolution: this.minRes,
        maxResolution: this.W / 200, enableRotation: false, smoothExtentConstraint: true
      });
      const idef = (ol.interaction.defaults && ol.interaction.defaults.defaults) || ol.interaction.defaults;
      this.map = new ol.Map({
        target: opts.target, layers, view: this.view, controls: [], maxTilesLoading: 24,
        interactions: idef({ altShiftDragRotate: false, pinchRotate: false, keyboard: false, shiftDragZoom: true })
      });
      this.map.on('postrender', (ev) => this.onPostRender(ev));
      this.map.on('pointerdown', () => this.skip());
      this.map.getViewport().addEventListener('wheel', () => this.skip(), { passive: true });
      window.addEventListener('resize', () => this.resizeFx());
      this.resizeFx();
    }

    /* ------------------------------------------------------------------ tiles */
    makeLayers(e) {
      const T = this.T, W = e.width, H = e.height;
      const fullL = Math.ceil(Math.log2(Math.max(W, H)));
      const minL = fullL - Math.max(0, Math.ceil(Math.log2(Math.max(W, H) / T)));
      const lv = e.levels || {};
      const fullMax = Math.min(lv.full_max != null ? lv.full_max : fullL, fullL);
      const maxL = Math.min(lv.max != null ? lv.max : fullL, fullL);
      const tmpl = this.base + e.tiles;
      const k = this.W / W;      // eras are drawn in the first era's pixel space (same framing assumed)
      const ext = [0, -this.H, this.W, 0];
      const url = (L, x, y) => tmpl.replace('{level}', L).replace('{x}', x).replace('{y}', y);
      const load = (tile, src) => {
        const img = new Image();
        img.decoding = 'async';
        img.onload = () => {
          let el = img;
          if (img.naturalWidth !== T || img.naturalHeight !== T) {
            const c = document.createElement('canvas');
            c.width = T; c.height = T;
            c.getContext('2d').drawImage(img, 0, 0);
            el = c;
          }
          tile.setImage(el);
        };
        img.onerror = () => tile.setState(3);
        img.src = src;
      };
      const mk = (L0, L1, has) => {
        const res = [];
        for (let L = L0; L <= L1; L++) res.push(Math.pow(2, fullL - L) * k);
        const grid = new ol.tilegrid.TileGrid({ extent: ext, origin: [0, 0], resolutions: res, tileSize: T * 1 });
        return new ol.source.TileImage({
          projection: this.proj, tileGrid: grid, transition: reduced() ? 0 : 380, wrapX: false,
          tileUrlFunction: (tc) => {
            if (!tc) return undefined;
            const L = L0 + tc[0], x = tc[1], y = tc[2];
            if (has && !has(L, x, y)) return undefined;
            return url(L, x, y);
          },
          tileLoadFunction: load
        });
      };
      const out = [];
      const base = new ol.layer.Tile({ source: mk(minL, fullMax), preload: 2, visible: false, zIndex: 1,
        className: `era-${e.id}-base` });
      base.set('era', e.id);
      out.push(base);
      if (maxL > fullMax) {
        // sparse deep levels: tiles listed in the era's sparse index; missing ones stay transparent so the
        // upscaled base level shows through
        let idx = null;
        if (e.sparse_index) fetchJSON(this.base + e.sparse_index).then((j) => {
          idx = {};
          Object.keys(j).forEach((L) => (idx[L] = new Set(j[L])));
          detail.getSource().refresh();
        }).catch(() => {});
        const has = (L, x, y) => !!(idx && idx[L] && idx[L].has(x + '_' + y));
        const detail = new ol.layer.Tile({ source: mk(fullMax + 1, maxL, has), visible: false, zIndex: 1,
          className: `era-${e.id}-detail`, maxResolution: Math.pow(2, fullL - fullMax) * k * 0.75 });
        detail.set('era', e.id);
        out.push(detail);
      }
      out.forEach((l) => l.on('postrender', (ev) => this.applyMask(l, ev)));
      return out;
    }

    setLayerState(id, visible, z) {
      (this.layers[id] || []).forEach((l) => { l.setVisible(visible); if (z != null) l.setZIndex(z); });
    }

    /* ------------------------------------------------------------------ projection */
    px(lon, lat, era) {
      const e = this.E[era || this.era || this.eraList[0]];
      const k = this.W / e.width;
      const Q = e.lonlat_to_px_quadratic;
      if (Q && Q.coef) {
        // terms: lon, lat, 1, lon^2, lon*lat, lat^2 (more exact than the affine at deep zoom)
        const t = [lon, lat, 1, lon * lon, lon * lat, lat * lat];
        const f = (c) => c.reduce((s, v, i) => s + v * t[i], 0);
        return [f(Q.coef[0]) * k, f(Q.coef[1]) * k];
      }
      const M = e.lonlat_to_px;
      return [(M[0][0] * lon + M[0][1] * lat + M[0][2]) * k, (M[1][0] * lon + M[1][1] * lat + M[1][2]) * k];
    }

    metresToPx(m, era) {
      const e = this.E[era || this.era || this.eraList[0]];
      const wm = (e.camera && e.camera.width_m) || 68000;
      return (m / wm) * this.W;
    }

    /* screen transform of the current frame: css = img * s + (ox, oy) */
    frameT(fs) {
      const vs = fs ? fs.viewState : { center: this.view.getCenter(), resolution: this.view.getResolution() };
      const size = fs ? fs.size : this.map.getSize() || [1, 1];
      const s = 1 / vs.resolution;
      return { s, ox: size[0] / 2 - vs.center[0] * s, oy: size[1] / 2 + vs.center[1] * s, w: size[0], h: size[1] };
    }

    /* ------------------------------------------------------------------ view */
    padding() { return (this.o.padding && this.o.padding()) || { l: 0, r: 0, t: 0, b: 0 }; }

    homeRes() {
      const sz = this.map.getSize() || [window.innerWidth, window.innerHeight];
      const cover = Math.min(this.W / sz[0], this.H / sz[1]);
      const contain = Math.max(this.W / sz[0], this.H / sz[1]);
      return sz[0] / sz[1] < 1.2 ? Math.min(contain, (this.W * 0.86) / sz[0]) : cover;
    }

    fitTarget(b) {
      // b = [x0, y0, x1, y1] img px -> {center, resolution} inside the padded free area
      const sz = this.map.getSize() || [window.innerWidth, window.innerHeight];
      const p = this.padding();
      const fw = Math.max(120, sz[0] - p.l - p.r), fh = Math.max(120, sz[1] - p.t - p.b);
      let res = Math.max((b[2] - b[0]) / fw, (b[3] - b[1]) / fh);
      res = clamp(res, this.minRes, this.homeRes());
      const cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2;
      return { center: [cx - ((p.l - p.r) / 2) * res, -cy + ((p.t - p.b) / 2) * res], resolution: res };
    }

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

    homeTarget() {
      const res = this.homeRes();
      return { center: [this.W / 2, -this.H / 2], resolution: res };
    }

    home(dur) { this.skip(); return this.flyTo(this.homeTarget(), dur); }

    zoomBy(f) {
      this.skip();
      const v = this.view;
      v.cancelAnimations();
      const r = clamp(v.getResolution() / f, this.minRes, this.W / 200);
      v.animate({ resolution: r, duration: reduced() ? 0 : 280 });
    }

    presetTarget(p) {
      const [x, y] = this.px(p.lon, p.lat);
      const w = this.metresToPx(p.width_m);
      return this.fitTarget([x - w / 2, y - w * 0.28, x + w / 2, y + w * 0.28]);
    }

    targetFor(ev, hl) {
      if (ev.lon == null) return this.homeTarget();
      const [x, y] = this.px(ev.lon, ev.lat, ev.era);
      const big = /reclamation|port_airport|zoning_plan/.test(ev.c);
      let w = this.metresToPx(big ? 11000 : 4800);
      let b = [x - w / 2, y - w * 0.3, x + w / 2, y + w * 0.3];
      if (hl) {
        const g = this.hlBounds(hl, ev.era);
        if (g) {
          const minW = this.metresToPx(3600);
          const cx = (g[0] + g[2]) / 2, cy = (g[1] + g[3]) / 2;
          const hw = Math.max(minW, (g[2] - g[0]) * 1.8) / 2, hh = Math.max(minW * 0.56, (g[3] - g[1]) * 1.8) / 2;
          b = [Math.min(cx - hw, x - minW / 3), Math.min(cy - hh, y - minW / 4), Math.max(cx + hw, x + minW / 3),
            Math.max(cy + hh, y + minW / 4)];
        }
      }
      return this.fitTarget(b);
    }

    /* ------------------------------------------------------------------ change data */
    loadChanges(era) {
      if (!this.cache[era]) {
        if (!this._index) this._index = fetchJSON(this.changesBase + 'index.json').catch(() => ({ files: {} }));
        this.cache[era] = this._index.then((ix) => {
          const f = (n) => (ix.files && ix.files[`${n}_${era}`] ? fetchJSON(this.changesBase + ix.files[`${n}_${era}`]).catch(() => null) : null);
          return Promise.all([f('land'), f('coast'), f('zoning'), f('items')]);
        }).then(([land, coast, zoning, items]) => ({ land, coast, zoning, items }));
      }
      return this.cache[era];
    }

    loadEventHl() {
      if (!this._hl) this._hl = fetchJSON(this.changesBase + 'events.json').catch(() => ({})).then((j) => (this.hlData = j));
      return this._hl;
    }

    /* where the event's pin stands: on top of the highlighted model if there is one, else on the ground point */
    pinAnchor(ev) {
      const hl = this.hlData && this.hlData[ev.id];
      if (hl && hl.kind === 'rise' && hl.boxes && hl.boxes.length) {
        const k = this.W / (hl.px_width || this.W);
        const q = hl.boxes[0].box || hl.boxes[0];
        return [((q[0] + q[2]) / 2) * k, q[1] * k];
      }
      return ev.lon == null ? null : this.px(ev.lon, ev.lat, ev.era);
    }

    /* geometry helpers: a coordinate list in the file's space -> img px */
    toPx(pt, space, era, kpx) {
      if (space === 'px') return [pt[0] * kpx, pt[1] * kpx];
      return this.px(pt[0], pt[1], era);
    }

    ringPath(rings, space, era, kpx, key) {
      const ck = key && key + '|' + era;
      if (ck && this.pathCache.has(ck)) return this.pathCache.get(ck);
      const p = new Path2D();
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      const pts = [];
      rings.forEach((r) => {
        r.forEach((c, i) => {
          const [x, y] = this.toPx(c, space, era, kpx);
          pts.push([x, y]);
          if (x < x0) x0 = x; if (y < y0) y0 = y; if (x > x1) x1 = x; if (y > y1) y1 = y;
          if (i) p.lineTo(x, y); else p.moveTo(x, y);
        });
        p.closePath();
      });
      const out = { path: p, bbox: [x0, y0, x1, y1], pts };
      if (ck) this.pathCache.set(ck, out);
      return out;
    }

    linePaths(lines, space, era, key) {
      const ck = key + '|' + era;
      if (this.pathCache.has(ck)) return this.pathCache.get(ck);
      const p = new Path2D();
      lines.forEach((l) => l.forEach((c, i) => {
        const [x, y] = this.toPx(c, space, era, 1);
        if (i) p.lineTo(x, y); else p.moveTo(x, y);
      }));
      this.pathCache.set(ck, p);
      return p;
    }

    /* a reclamation patch with its sweep axis (from the old shore outward) */
    patchGeom(f, space, era, key) {
      const g = this.ringPath(f.rings, space, era, 1, key);
      const o = this.toPx(f.o || f.c, space, era, 1);
      let c = f.c ? this.toPx(f.c, space, era, 1) : [(g.bbox[0] + g.bbox[2]) / 2, (g.bbox[1] + g.bbox[3]) / 2];
      let dx = c[0] - o[0], dy = c[1] - o[1];
      const n = Math.hypot(dx, dy);
      if (n < 1e-6) { dx = 0; dy = -1; } else { dx /= n; dy /= n; }
      let s0 = Infinity, s1 = -Infinity;
      g.pts.forEach(([x, y]) => { const s = (x - o[0]) * dx + (y - o[1]) * dy; if (s < s0) s0 = s; if (s > s1) s1 = s; });
      return Object.assign({}, g, { o, d: [dx, dy], s0, s1, c, ha: f.ha, y: f.y });
    }

    hlBounds(hl, era) {
      let b = null;
      const add = (q) => { b = b ? [Math.min(b[0], q[0]), Math.min(b[1], q[1]), Math.max(b[2], q[2]), Math.max(b[3], q[3])] : q.slice(); };
      if (hl.kind === 'rise' || hl.boxes) {
        const k = this.W / (hl.px_width || this.W);
        (hl.boxes || []).forEach((bx) => { const q = bx.box || bx; add([q[0] * k, q[1] * k, q[2] * k, q[3] * k]); });
      }
      (hl.patches || []).forEach((f) => add(this.ringPath(f.rings, hl.space || 'lonlat', era, 1).bbox));
      return b;
    }

    /* ------------------------------------------------------------------ rendering hooks */
    halfPlane(g, s, keepBelow) {
      // polygon of points with (p - o).d <= s (keepBelow) or >= s
      const B = 1e6, [ox, oy] = g.o, [dx, dy] = g.d, nx = -dy, ny = dx;
      const a = keepBelow ? -B : B;
      const p = new Path2D();
      const P = (u, v) => [ox + dx * u + nx * v, oy + dy * u + ny * v];
      [P(s, -B), P(s, B), P(a, B), P(a, -B)].forEach((q, i) => (i ? p.lineTo(q[0], q[1]) : p.moveTo(q[0], q[1])));
      p.closePath();
      return p;
    }

    drawMaskItems(ctx, items, now, w, h, T) {
      items.forEach((it) => {
        const p = ease(prog(now, it.t0, it.dur));
        ctx.save();
        if (it.type === 'cmp') {
          const xi = (this.cmpX * T.w - T.ox) / T.s;
          ctx.fillRect(-1e7, -1e7, xi + 1e7, 2e7);
        } else if (it.type === 'all') {
          ctx.globalAlpha = it.invert ? 1 - p : p;
          ctx.setTransform(1, 0, 0, 1, 0, 0);
          ctx.fillRect(0, 0, w, h);
        } else if (it.type === 'sweep') {
          const g = it.g;
          const s = it.reverse ? g.s1 - p * (g.s1 - g.s0) : g.s0 + p * (g.s1 - g.s0);
          // forward reveal: (p-o).d <= s; reverse (land retreats): >= s.  invert = the part not yet revealed
          const below = it.reverse ? !!it.invert : !it.invert;
          if (p <= 0 && !it.invert) { ctx.restore(); return; }
          if (!(p >= 1 && !it.invert)) ctx.clip(this.halfPlane(g, s, below));
          if (!(p >= 1 && it.invert)) ctx.fill(g.path);
        } else if (it.type === 'rise') {
          const [x0, y0, x1, y1] = it.box;
          const yy = y1 - p * (y1 - y0);
          if (it.invert) ctx.fillRect(x0, y0, x1 - x0, yy - y0);
          else ctx.fillRect(x0, yy, x1 - x0, y1 - yy);
        } else if (it.type === 'fade') {
          ctx.globalAlpha = it.invert ? 1 - p : p;
          if (it.box) ctx.fillRect(it.box[0], it.box[1], it.box[2] - it.box[0], it.box[3] - it.box[1]);
          else ctx.fill(it.path);
        }
        ctx.restore();
      });
    }

    applyMask(layer, ev) {
      const m = this.masks[layer.get('era')];
      if (!m) return;
      const ctx = ev.context, cw = ctx.canvas.width, ch = ctx.canvas.height;
      const mc = this.maskCanvas;
      if (mc.width !== cw || mc.height !== ch) { mc.width = cw; mc.height = ch; }
      const mx = mc.getContext('2d');
      mx.setTransform(1, 0, 0, 1, 0, 0);
      mx.clearRect(0, 0, cw, ch);
      const T = this.frameT(ev.frameState);
      const a = ol.render.getRenderPixel(ev, [T.ox, T.oy]);
      const b = ol.render.getRenderPixel(ev, [T.ox + T.s * 1000, T.oy + T.s * 1000]);
      const sx = (b[0] - a[0]) / 1000, sy = (b[1] - a[1]) / 1000;
      mx.setTransform(sx, 0, 0, sy, a[0], a[1]);
      mx.fillStyle = '#000';
      this.drawMaskItems(mx, m.items, performance.now(), cw, ch, T);
      ctx.save();
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.globalCompositeOperation = 'destination-in';
      ctx.drawImage(mc, 0, 0);
      ctx.restore();
    }

    resizeFx() {
      const c = this.fxCanvas, dpr = window.devicePixelRatio || 1;
      const w = c.clientWidth || window.innerWidth, h = c.clientHeight || window.innerHeight;
      if (c.width !== Math.round(w * dpr) || c.height !== Math.round(h * dpr)) {
        c.width = Math.round(w * dpr);
        c.height = Math.round(h * dpr);
      }
    }

    onFrame(fn) { this.frameFns.push(fn); }

    onPostRender(ev) {
      const T = this.frameT(ev.frameState);
      this.lastT = T;
      this.drawFx(T);
      this.frameFns.forEach((fn) => fn(T));
    }

    /* ------------------------------------------------------------------ effects overlay */
    drawFx(T) {
      const c = this.fxCanvas, ctx = c.getContext('2d'), dpr = window.devicePixelRatio || 1;
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.clearRect(0, 0, c.width, c.height);
      const now = performance.now();
      const S = T.s;
      ctx.setTransform(dpr * S, 0, 0, dpr * S, dpr * T.ox, dpr * T.oy);
      const px = (v) => v / S;     // css px -> img px at this zoom
      if (this.showChanges && this.changeOverlay) this.drawChangeOverlay(ctx, px);
      this.fx = this.fx.filter((f) => now < f.t1);
      this.fx.forEach((f) => {
        const p = prog(now, f.t0, f.t1 - f.t0);
        if (now < f.t0) return;
        ctx.save();
        if (f.type === 'ghost') {
          const fin = prog(now, f.t0, 250), fout = 1 - prog(now, f.t1 - 700, 700);
          ctx.globalAlpha = 0.9 * Math.min(fin, fout);
          ctx.lineJoin = 'round';
          ctx.lineWidth = px(3.6);
          ctx.strokeStyle = 'rgba(255,255,255,.55)';
          ctx.stroke(f.path);
          ctx.lineWidth = px(2);
          ctx.setLineDash([px(7), px(5)]);
          ctx.strokeStyle = INK;
          ctx.stroke(f.path);
        } else if (f.type === 'sand') {
          const a = f.peak * (p < 0.15 ? p / 0.15 : 1 - (p - 0.15) / 0.85);
          ctx.fillStyle = `rgba(${SAND},${clamp(a, 0, 1)})`;
          ctx.fill(f.path);
          ctx.globalAlpha = clamp(a * 1.4, 0, 1);
          ctx.lineWidth = px(2.6);
          ctx.strokeStyle = '#E08A1E';
          ctx.stroke(f.path);
        } else if (f.type === 'label') {
          const a = p < 0.12 ? p / 0.12 : p > 0.8 ? (1 - p) / 0.2 : 1;
          this.drawLabel(ctx, px, f.x, f.y, f.text, a);
        } else if (f.type === 'pulse') {
          const [x0, y0, x1, y1] = f.box;
          const rise = 1 - p;
          ctx.globalAlpha = clamp(rise * 1.4, 0, 1);
          ctx.strokeStyle = f.color || ACC;
          ctx.lineWidth = px(2.6);
          const g = px(3 + 10 * p);
          ctx.beginPath();
          ctx.roundRect ? ctx.roundRect(x0 - g, y0 - g, x1 - x0 + 2 * g, y1 - y0 + 2 * g, px(5)) :
            ctx.rect(x0 - g, y0 - g, x1 - x0 + 2 * g, y1 - y0 + 2 * g);
          ctx.stroke();
        } else if (f.type === 'ring') {
          ctx.globalAlpha = 1 - p;
          ctx.strokeStyle = f.color || ACC;
          ctx.lineWidth = px(3);
          ctx.beginPath();
          ctx.arc(f.x, f.y, px(8 + 40 * p), 0, Math.PI * 2);
          ctx.stroke();
        } else if (f.type === 'outline') {
          const a = p < 0.2 ? p / 0.2 : 1 - (p - 0.2) / 0.8;
          ctx.globalAlpha = clamp(a, 0, 1);
          ctx.strokeStyle = f.color || ACC;
          ctx.lineWidth = px(2.4);
          ctx.stroke(f.path);
        } else if (f.type === 'gone') {
          ctx.globalAlpha = 1 - p;
          ctx.strokeStyle = INK;
          ctx.lineWidth = px(1.6);
          ctx.setLineDash([px(4), px(3)]);
          const [x0, y0, x1, y1] = f.box;
          ctx.strokeRect(x0, y0, x1 - x0, y1 - y0);
        } else if (f.type === 'zoning') {
          const a = Math.min(1, 1.6 * Math.sin(Math.PI * p));
          ctx.globalAlpha = clamp(a, 0, 1);
          ctx.lineWidth = px(3);
          ctx.setLineDash([px(0.5), px(4.5)]);
          ctx.lineCap = 'round';
          f.items.forEach((z) => { ctx.strokeStyle = z.col; ctx.stroke(z.path); });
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

    hatch() {
      if (!this._hatch) {
        const c = document.createElement('canvas');
        c.width = c.height = 10;
        const x = c.getContext('2d');
        x.fillStyle = `rgba(${SAND},0.45)`;
        x.fillRect(0, 0, 10, 10);
        x.strokeStyle = 'rgba(160,110,30,0.85)';
        x.lineWidth = 1.6;
        x.beginPath();
        x.moveTo(-2, 12); x.lineTo(12, -2);
        x.moveTo(-2, 2); x.lineTo(2, -2);
        x.moveTo(8, 12); x.lineTo(12, 8);
        x.stroke();
        this._hatch = c;
      }
      return this._hatch;
    }

    drawChangeOverlay(ctx, px) {
      const o = this.changeOverlay;
      const pat = ctx.createPattern(this.hatch(), 'repeat');
      if (pat.setTransform) pat.setTransform(new DOMMatrix().scale(px(1)));
      ctx.save();
      o.zoning.forEach((z) => {
        ctx.lineWidth = px(2);
        ctx.setLineDash([px(1), px(3.4)]);
        ctx.lineCap = 'round';
        ctx.strokeStyle = z.col;
        ctx.stroke(z.path);
      });
      ctx.setLineDash([]);
      o.land.forEach((g) => {
        ctx.fillStyle = pat;
        ctx.fill(g.path);
        ctx.lineWidth = px(1.4);
        ctx.strokeStyle = '#A9741F';
        ctx.stroke(g.path);
      });
      o.gone.forEach((b) => {
        ctx.lineWidth = px(2);
        ctx.setLineDash([px(4), px(3)]);
        ctx.strokeStyle = RED;
        ctx.strokeRect(b[0], b[1], b[2] - b[0], b[3] - b[1]);
      });
      ctx.setLineDash([]);
      o.added.forEach((b) => {
        ctx.lineWidth = px(2.2);
        ctx.strokeStyle = TEAL;
        ctx.strokeRect(b[0] - px(2), b[1] - px(2), b[2] - b[0] + px(4), b[3] - b[1] + px(4));
      });
      ctx.restore();
    }

    async setShowChanges(on) {
      this.showChanges = on;
      if (on) await this.buildChangeOverlay(this.era);
      this.map.render();
    }

    async buildChangeOverlay(era) {
      const i = this.eraList.indexOf(era);
      if (i <= 0) { this.changeOverlay = { land: [], zoning: [], gone: [], added: [], era }; return; }
      const d = await this.loadChanges(era);
      if (era !== this.era) return;
      const kpx = d.items ? this.W / (d.items.px_width || this.W) : 1;
      const box = (b) => [b[0] * kpx, b[1] * kpx, b[2] * kpx, b[3] * kpx];
      this.changeOverlay = {
        era,
        land: ((d.land && d.land.patches) || []).map((f, j) => this.ringPath(f.rings, d.land.space, era, 1, `land${era}-${j}`)),
        zoning: ((d.zoning && d.zoning.polys) || []).map((z, j) => Object.assign(this.ringPath(z.rings, d.zoning.space, era, 1, `zon${era}-${j}`), { col: z.col })),
        added: ((d.items && d.items.new) || []).map((it) => box(it.box)),
        gone: ((d.items && d.items.gone) || []).map((it) => box(it.box))
      };
    }

    setCompare(on, xFrac) {
      const i = this.eraList.indexOf(this.era);
      const pe = i > 0 ? this.eraList[i - 1] : null;
      if (this._cmpEra && (!on || this._cmpEra !== pe)) {
        delete this.masks[this._cmpEra];
        if (this._cmpEra !== this.era) this.setLayerState(this._cmpEra, false, 1);
        this._cmpEra = null;
      }
      if (on && pe) {
        this._cmpEra = pe;
        this.cmpX = xFrac;
        this.masks[pe] = { items: [{ type: 'cmp' }] };
        this.setLayerState(pe, true, 3);
      }
      this.map.render();
    }

    /* ------------------------------------------------------------------ animation loop */
    kick(until) {
      this.animUntil = Math.max(this.animUntil || 0, until);
      if (this.raf) return;
      const tick = () => {
        this.map.render();
        if (performance.now() < this.animUntil || this.fx.length) this.raf = requestAnimationFrame(tick);
        else { this.raf = null; this.map.render(); }
      };
      this.raf = requestAnimationFrame(tick);
    }

    addFx(f) { this.fx.push(f); this.kick(f.t1); }

    /* ------------------------------------------------------------------ eras */
    showEraNow(id) {
      Object.keys(this.layers).forEach((k) => this.setLayerState(k, k === id, 1));
      this.masks = {};
      this.era = id;
      if (this.showChanges) this.buildChangeOverlay(id).then(() => this.map.render());
      this.map.render();
    }

    skip() {
      // jump any running transition / highlight to its end state
      if (this._finish) { const f = this._finish; this._finish = null; f(); }
    }

    waitTiles(ms) {
      return new Promise((resolve) => {
        let done = false;
        const fin = () => { if (!done) { done = true; this.map.un('rendercomplete', fin); resolve(); } };
        this.map.once('rendercomplete', fin);
        setTimeout(fin, ms);
        this.map.render();
      });
    }

    async eraTransition(from, to, seq) {
      if (from == null || from === to || reduced()) { this.showEraNow(to); return; }
      const iA = this.eraList.indexOf(from), iB = this.eraList.indexOf(to);
      const fwd = iB > iA;
      const span = fwd ? this.eraList.slice(iA + 1, iB + 1) : this.eraList.slice(iB + 1, iA + 1);
      const data = await Promise.all(span.map((e) => this.loadChanges(e)));
      const coastFrom = (await this.loadChanges(from)).coast;
      if (seq !== this.seq) return;
      // the incoming era, fully masked, loads its tiles under the outgoing one
      this.masks[to] = { items: [] };
      this.setLayerState(to, true, 2);
      this.setLayerState(from, true, 1);
      await this.waitTiles(1800);
      if (seq !== this.seq) {
        delete this.masks[to];
        if (this.era !== to) this.setLayerState(to, false, 1);
        return;
      }

      const D = 3000, t0 = performance.now() + 60, end = t0 + D;
      const items = [], gEra = to;
      // 1. ghost of the old coastline
      if (coastFrom && coastFrom.lines) {
        this.addFx({ type: 'ghost', path: this.linePaths(coastFrom.lines, coastFrom.space, gEra, `coast${from}`), t0, t1: end + 1400 });
      }
      // 2. land, year by year, sweeping out from the old shore (backwards in time: retreating)
      let patches = [];
      data.forEach((d, j) => ((d.land && d.land.patches) || []).forEach((f, q) => patches.push(Object.assign(
        this.patchGeom(f, d.land.space, gEra, `land${span[j]}-${q}`), { plan: f.plan }))));
      const years = [...new Set(patches.map((g) => g.y))].sort((a, b) => (fwd ? a - b : b - a));
      const ny = Math.max(1, years.length);
      const L0 = t0 + 0.06 * D, LD = 0.52 * D, dur = Math.max(380, (LD / ny) * 1.6);
      patches.forEach((g) => {
        const k = years.indexOf(g.y);
        const st = L0 + (k / ny) * LD;
        items.push({ type: 'sweep', g, t0: st, dur, reverse: !fwd });
        if (fwd) this.addFx({ type: 'sand', path: g.path, t0: st, t1: st + dur + 1300, peak: g.plan ? 0.5 : 0.85 });
      });
      // labels for big patches grouped by proximity: "+N ha · 2005–2008"
      if (fwd) {
        const groups = [];
        const R = this.metresToPx(3500);
        patches.forEach((g) => {
          const gr = groups.find((q) => Math.hypot(q.x - g.c[0], q.y - g.c[1]) < R);
          if (gr) { gr.ha += g.ha; gr.x = (gr.x * gr.n + g.c[0]) / (gr.n + 1); gr.y = (gr.y * gr.n + g.c[1]) / (gr.n + 1); gr.n++; gr.y0 = Math.min(gr.y0, g.y); gr.y1 = Math.max(gr.y1, g.y); }
          else groups.push({ x: g.c[0], y: g.c[1], ha: g.ha, n: 1, y0: g.y, y1: g.y, plan: g.plan });
        });
        groups.filter((q) => q.ha >= 40).forEach((q) => {
          const k = years.indexOf(q.y1);
          const st = L0 + (k / ny) * LD + dur * 0.6;
          const yr = q.y0 === q.y1 ? `${q.y0}` : `${q.y0}–${q.y1}`;
          const text = q.plan ? `+${Math.round(q.ha)} ha planned` : `+${Math.round(q.ha)} ha · ${yr}`;
          this.addFx({ type: 'label', x: q.x, y: q.y, text, t0: st, t1: st + 1900 });
        });
      }
      // 3. zoning changes of the newest edition pair: dotted flash in the new class colour + reveal
      const zd = fwd ? data[data.length - 1].zoning : (await this.loadChanges(from)).zoning;
      if (zd && zd.polys && zd.polys.length) {
        const zi = zd.polys.map((z, j) => Object.assign(this.ringPath(z.rings, zd.space, gEra, 1, `zon${zd.era}-${j}`), { col: z.col }));
        this.addFx({ type: 'zoning', items: zi, t0: t0 + 0.3 * D, t1: t0 + 0.92 * D });
        zi.forEach((z) => items.push({ type: 'fade', path: z.path, t0: t0 + 0.42 * D, dur: 0.25 * D }));
      }
      // 4. landmarks rise (or dissolve)
      let up = [], down = [];
      data.forEach((d) => {
        if (!d.items) return;
        const k = this.W / (d.items.px_width || this.W);
        const bx = (it) => ({ id: it.id, y: it.y, box: it.box.map((v) => v * k) });
        (fwd ? d.items.new : d.items.gone).forEach((it) => up.push(bx(it)));
        (fwd ? d.items.gone : d.items.new).forEach((it) => down.push(bx(it)));
      });
      const upIds = new Set(up.map((u) => u.id));
      down = down.filter((d) => !upIds.has(d.id));
      up.sort((a, b) => a.y - b.y);
      up.forEach((it, j) => {
        const st = t0 + 0.42 * D + (up.length > 1 ? (j / (up.length - 1)) * 0.3 * D : 0);
        items.push({ type: 'rise', box: it.box, t0: st, dur: 0.24 * D });
        this.addFx({ type: 'pulse', box: it.box, t0: st + 0.2 * D, t1: st + 0.2 * D + 800 });
      });
      down.forEach((it) => {
        items.push({ type: 'fade', box: it.box, t0: t0 + 0.3 * D, dur: 0.35 * D });
        this.addFx({ type: 'gone', box: it.box, t0: t0 + 0.3 * D, t1: end + 900 });
      });
      // 5. whatever else differs settles in at the end
      items.push({ type: 'all', t0: t0 + 0.86 * D, dur: 0.14 * D });
      this.masks[to] = { items };
      this.kick(end + 50);
      await new Promise((resolve) => {
        let fin = false;
        const finish = (skipped) => {
          if (fin) return;
          fin = true;
          clearTimeout(timer);
          this._finish = null;
          delete this.masks[to];
          this.setLayerState(from, false, 1);
          this.setLayerState(to, true, 1);
          this.era = to;
          if (skipped) this.fx = [];
          this.map.render();
          resolve();
        };
        const timer = setTimeout(() => finish(false), end - performance.now() + 30);
        this._finish = () => finish(true);
      });
      this.era = to;
      if (this.showChanges) await this.buildChangeOverlay(to);
    }

    /* ------------------------------------------------------------------ one event */
    async showEvent(ev, opts) {
      opts = opts || {};
      this.skip();
      const seq = ++this.seq;
      const hlAll = await this.loadEventHl();
      if (seq !== this.seq) return;
      const hl = hlAll[ev.id];
      const target = this.targetFor(ev, hl);
      const eraChange = this.era !== ev.era;
      if (this.era == null) { this.showEraNow(ev.era); }
      await this.flyTo(target, opts.instant ? 0 : (eraChange ? 1100 : 1300));
      if (seq !== this.seq) return;
      if (this.era !== ev.era) await this.eraTransition(this.era, ev.era, seq);
      if (seq !== this.seq) return;
      await this.highlight(ev, hl, seq, eraChange);
    }

    async highlight(ev, hl, seq, afterTransition) {
      const now = performance.now();
      if (ev.lon != null && !hl) {
        const [x, y] = this.px(ev.lon, ev.lat, ev.era);
        this.addFx({ type: 'ring', x, y, t0: now, t1: now + 1200 });
        return;
      }
      if (!hl) return;
      const era = ev.era;
      const i = this.eraList.indexOf(era);
      const before = i > 0 ? this.eraList[i - 1] : null;
      const d = await this.loadChanges(era);
      if (seq !== this.seq) return;
      const newIds = new Set(((d.items && d.items.new) || []).map((it) => it.id));
      const items = [];
      const t0 = performance.now() + 80;
      let D = 1300;
      if (hl.kind === 'rise') {
        const k = this.W / (hl.px_width || this.W);
        hl.boxes.forEach((bx) => {
          const box = (bx.box || bx).map((v) => v * k);
          const rises = before && !afterTransition && (bx.id ? newIds.has(bx.id) : true) && ev.c !== 'demolition_closure';
          if (rises) items.push({ type: 'rise', box, t0, dur: 1000, invert: true });
          this.addFx({ type: 'pulse', box, t0: t0 + (rises ? 900 : 0), t1: t0 + (rises ? 900 : 0) + 900 });
          this.addFx({ type: 'pulse', box, t0: t0 + (rises ? 1350 : 450), t1: t0 + (rises ? 1350 : 450) + 900 });
        });
      } else if (hl.kind === 'patch') {
        D = 1500;
        hl.patches.forEach((f, j) => {
          const g = this.patchGeom(f, hl.space || 'lonlat', era, `hl${ev.id}-${j}`);
          if (before && !afterTransition) items.push({ type: 'sweep', g, t0, dur: 1300, invert: true });
          this.addFx({ type: 'sand', path: g.path, t0: t0 + (afterTransition ? 0 : 200), t1: t0 + 2300, peak: 0.55 });
          this.addFx({ type: 'outline', path: g.path, t0, t1: t0 + 2000, color: ACC });
          if (j === 0 && g.ha >= 15) {
            this.addFx({ type: 'label', x: g.c[0], y: g.c[1], text: `+${Math.round(g.ha)} ha · ${g.y}`, t0: t0 + 900, t1: t0 + 3000 });
          }
        });
      }
      if (!items.length || !before) { this.kick(t0 + D); return; }
      this.masks[before] = { items };
      this.setLayerState(before, true, 3);
      this.kick(t0 + D + 60);
      await new Promise((resolve) => {
        let fin = false;
        const finish = (skipped) => {
          if (fin) return;
          fin = true;
          clearTimeout(timer);
          this._finish = null;
          delete this.masks[before];
          if (this.era !== before) this.setLayerState(before, false, 1);
          if (skipped) this.fx = [];
          this.map.render();
          resolve();
        };
        const timer = setTimeout(() => finish(false), t0 + D - performance.now() + 40);
        this._finish = () => finish(true);
      });
    }
  }

  window.LandMap = LandMap;
})();
