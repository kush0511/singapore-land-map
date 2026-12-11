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
  // zoning class names as the map key words them (the capture files use planning terms)
  const ZON_LABELS = { res: 'Homes', com: 'Offices & shops', ind: 'Industry', port: 'Port', airport: 'Airport',
    civic: 'Schools & civic', def: 'Defence', reserve: 'Reserve', road: 'Roads & rail', util: 'Utilities',
    park: 'Parks & nature', sports: 'Sports & golf', farm: 'Farms', cemetery: 'Cemetery', water: 'Water' };
  const RM = window.matchMedia('(prefers-reduced-motion: reduce)');
  const reduced = () => RM.matches;
  const HOLO = '#FF5E57', HOLO_EDGE = '#FF7B70', INK = '#1E2B3C', SAND = '244,205,130', TEAL = '#0E9C8F', GHOST = '#5E6672';
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = (p) => (p <= 0 ? 0 : p >= 1 ? 1 : p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2);
  const fetchJSON = (u) => fetch(u).then((r) => { if (!r.ok) throw new Error(u + ' ' + r.status); return r.json(); });
  const P1 = 1200, P2 = 1300, RIM = 2000;

  /* Zoom feel. Each wheel event zooms at once, about the cursor, in proportion to its delta (no buffering, no animated
     steps, no snapping to whole zoom levels), so a trackpad swipe and its momentum tail track the fingers.
     WHEEL: a firm two-finger swipe (~750 px of deltaY with momentum) is ~3 doublings; whole island to L4 is two swipes.
     PINCH: ctrl+wheel (Chrome / Edge / Firefox send deltaY ~ -100 ln(scale)); a 2x pinch is ~1.5 doublings.
     SAFARI_PINCH: doublings per doubling of Safari's gesturechange scale.
     Large single deltas (mouse-wheel notches) are eased over NOTCH_MS instead of jumping. */
  const ZOOM = {
    WHEEL_DOUBLINGS_PER_PX: 1 / 250,
    PINCH_DOUBLINGS_PER_PX: 1 / 45,
    SAFARI_PINCH: 1.5,
    NOTCH_PX: 50,
    NOTCH_MS: 140,
    END_MS: 180,
    BUTTON_MS: 200,
    TILE_FADE_MS: 220
  };
  const BMP_CACHE = 384;           // decoded tile bitmaps kept (plain era tiles and per-year composites)
  /* canvases render at most 2 device px per CSS px: the tiles are 2x, so 3x screens only paid fill rate */
  const canvasDpr = () => Math.min(2, window.devicePixelRatio || 1);
  const TILE_CACHE = 128;          // tiles each OL layer keeps; revisits are served instantly from the bitmap cache
  const BATCH_HOLD_MS = 1500;      // longest a finished tile waits for the rest of its view

  /* hand a decoded image to an OL tile; a failed load is retried with backoff instead of staying wrong all session */
  /* Tiles are revealed a whole view at a time: a finished tile waits until every tile its source is still loading has
     arrived (or BATCH_HOLD_MS pass), then they all go in together and fade in as one. Until then OpenLayers keeps
     drawing the coarser level, so the map sharpens in one step instead of square by square. */
  function tileBatch(src) {
    if (!src._batch) src._batch = { n: 0, held: [], timer: null, onFlush: null };
    return src._batch;
  }
  function flushBatch(bt) {
    clearTimeout(bt.timer);
    bt.timer = null;
    const h = bt.held;
    bt.held = [];
    h.forEach((f) => f());
    if (h.length && bt.onFlush) bt.onFlush();
  }
  function fillTile(tile, p, retry, bt) {
    if (bt) bt.n++;
    const settle = () => {
      if (!bt) return;
      bt.n--;
      if (bt.n <= 0) { bt.n = 0; flushBatch(bt); }
      else if (bt.held.length && !bt.timer) bt.timer = setTimeout(() => flushBatch(bt), BATCH_HOLD_MS);
    };
    p.then((im) => {
      if (bt) bt.held.push(() => { if (tile.getState() === 1) tile.setImage(im); });
      else tile.setImage(im);
      settle();
    }, () => {
      tile.setState(3);                                  // ERROR frees the tile queue slot
      const n = (tile._tries = (tile._tries || 0) + 1);
      if (n <= 3) setTimeout(() => { if (tile.getState() === 3) retry(); }, 500 * Math.pow(2, n));
      settle();
    });
  }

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
  function sigOf(list) {
    let h = 5381;
    for (const c of list) {
      const k = c.kind + ':' + c.id;
      for (let i = 0; i < k.length; i++) h = ((h << 5) + h + k.charCodeAt(i)) | 0;
    }
    return list.length + '.' + (h >>> 0).toString(36);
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
      this.setupGrid();
      this.bmp = new Map();          // tile bitmap LRU: key -> Promise<ImageBitmap|canvas>
      // sized to the screen: the view's tiles, the next level down (pre-rendered, 4x) and room to go back
      const gt = this.retina ? this.T / 2 : this.T;
      const viewTiles = (Math.ceil(window.innerWidth / gt) + 1) * (Math.ceil(window.innerHeight / gt) + 1);
      this.bmpMax = clamp(viewTiles * 6, 160, BMP_CACHE);
      const layers = this.eraList.map((id) => (this.layers[id] = this.makeLayer(id)));
      // the year at rest: one layer whose tiles are era A with era B already masked in (see makeYearSource)
      this.comp = new ol.layer.Tile({ preload: Infinity, cacheSize: TILE_CACHE, visible: false, zIndex: 0, className: 'era era-comp', useInterimTilesOnError: true });
      this.compSources = new Map();
      layers.push(this.comp);
      this.minRes = 0.75;            // where the old overshoot settled; now the hard stop
      this.maxRes = this.W / 200;
      this.view = new ol.View({
        projection: this.proj, extent, showFullExtent: true, constrainOnlyCenter: false,
        center: [this.W / 2, -this.H / 2], resolution: this.W / 1200, minResolution: this.minRes,
        maxResolution: this.maxRes, enableRotation: false, smoothExtentConstraint: true
      });
      const idef = (ol.interaction.defaults && ol.interaction.defaults.defaults) || ol.interaction.defaults;
      this.map = new ol.Map({
        target: opts.target, layers, view: this.view, controls: [], maxTilesLoading: 64,
        pixelRatio: canvasDpr(),
        // wheel and trackpad zoom are handled by onWheel (proportional, immediate); drag pan keeps OL's kinetic release
        interactions: idef({ altShiftDragRotate: false, pinchRotate: false, keyboard: false, shiftDragZoom: true,
          mouseWheelZoom: false, zoomDuration: ZOOM.BUTTON_MS })
      });
      this.map.on('postrender', (ev) => this.onPostRender(ev));
      // pre-render the next zoom level for the view whenever the map comes to rest
      this.map.on('movestart', () => this.cancelPrefetch());
      this.map.on('moveend', () => this.schedulePrefetch());
      this.wireZoom();
      window.addEventListener('resize', () => { this.resizeFx(); this._vpRect = null; });
      this.resizeFx();
    }

    /* ------------------------------------------------------------------ tiles (DZI, 1 px overlap)
       High-DPI screens (devicePixelRatio >= 1.5, and every era has an "hd" pyramid): the grid has 256 px tiles with
       tilePixelRatio 2, so each tile is one 512 px file from the next level down, drawn at one device pixel per file
       pixel instead of being upscaled. Down to the hd pyramid's max level the files are the hd renders (L0 / L1 art
       drawn at twice the pixel density, same level of detail); below that, the next ordinary level. */
    setupGrid() {
      const f = this.man.format || {};
      this.T = f.tile_size || 512;
      this.ov = f.overlap || 0;
      const eras = (this.man.eras && Object.values(this.man.eras)) || [];
      const any = eras[0] || {};
      this.maxZ = any.max_dzi_level || Math.ceil(Math.log2(Math.max(this.W, this.H)));
      this.minZ = this.maxZ - 9;   // DZI level 7: the whole island in ~75 px
      const dpr = window.devicePixelRatio || 1;
      this.hdMax = eras.length && eras.every((e) => e.hd && e.hd.max_dz) ? Math.min(...eras.map((e) => e.hd.max_dz)) : 0;
      this.retina = dpr >= 1.5 && this.hdMax > 0 && !/[?&]sd\b/.test(location.search);
      this.dzOff = this.retina ? 1 : 0;       // file level = grid level + dzOff
      const res = [];
      for (let z = this.minZ; z <= this.maxZ - this.dzOff; z++) res.push(Math.pow(2, this.maxZ - z));
      this.grid = new ol.tilegrid.TileGrid({ extent: [0, -this.H, this.W, 0], origin: [0, 0], resolutions: res,
        tileSize: this.retina ? this.T / 2 : this.T });
      this.tilePR = this.retina ? 2 : 1;
    }

    /* file for grid tile coordinate tc: { dz, x, y, hd } (DZI level of the file, and whether it is the hd pyramid) */
    fileOf(tc) {
      const dz = this.minZ + tc[0] + this.dzOff;
      return { dz, x: tc[1], y: tc[2], hd: this.retina && dz <= this.hdMax };
    }

    /* renderer level (L0-L4) whose art a file shows: hd files at dz 13 / 14 are L0 / L1 drawn at 2x */
    artLevel(dz, hd) {
      return hd ? clamp(dz - (this.maxZ - 3), 0, 4) : clamp(dz - (this.maxZ - 4), 0, 4);
    }

    tileUrl(era, dz, x, y, hd) {
      const er = (this.man.eras && this.man.eras[era]) || {};
      const tmpl = this.base + (hd && er.hd && er.hd.files ? er.hd.files
        : er.dzi ? er.dzi.replace(/\.dzi$/, '_files') : `${era}/${era}_files`);
      return `${tmpl}/${dz}/${x}_${y}.webp`;
    }

    /* LRU of decoded tiles. Decoding and the 1 px overlap crop happen in createImageBitmap, off the main thread. */
    cached(key, make) {
      let p = this.bmp.get(key);
      if (p) { this.bmp.delete(key); this.bmp.set(key, p); return p; }
      p = make();
      this.bmp.set(key, p);
      p.catch(() => this.bmp.delete(key));
      if (this.bmp.size > this.bmpMax) this.bmp.delete(this.bmp.keys().next().value);
      return p;
    }

    eraTile(era, dz, x, y, hd) {
      const T = this.T, sx = x > 0 ? this.ov : 0, sy = y > 0 ? this.ov : 0;
      const url = this.tileUrl(era, dz, x, y, hd);
      return this.cached(url, () => {
        if (window.createImageBitmap) {
          // a T x T crop past the image edge comes back transparent, like the old padded canvas
          return fetch(url).then((r) => (r.ok ? r.blob() : Promise.reject(new Error(url + ' ' + r.status))))
            .then((b) => createImageBitmap(b, sx, sy, T, T));
        }
        return new Promise((resolve, reject) => {
          const img = new Image();
          img.decoding = 'async';
          img.onload = () => {
            const c = document.createElement('canvas');
            c.width = T; c.height = T;
            c.getContext('2d').drawImage(img, sx, sy, Math.min(T, img.naturalWidth - sx), Math.min(T, img.naturalHeight - sy), 0, 0,
              Math.min(T, img.naturalWidth - sx), Math.min(T, img.naturalHeight - sy));
            resolve(c);
          };
          img.onerror = () => reject(new Error(url));
          img.src = url;
        });
      });
    }

    makeLayer(id) {
      const source = new ol.source.TileImage({
        projection: this.proj, tileGrid: this.grid, tilePixelRatio: this.tilePR, transition: reduced() ? 0 : ZOOM.TILE_FADE_MS, wrapX: false,
        tileUrlFunction: (tc) => (tc ? `${id}/${tc[0]}/${tc[1]}/${tc[2]}` : undefined),
        tileLoadFunction: (tile) => {
          const f = this.fileOf(tile.getTileCoord());
          fillTile(tile, this.eraTile(id, f.dz, f.x, f.y, f.hd), () => tile.load(), this.batchOf(source));
        }
      });
      // preload: every coarser level of the view is loaded too, so a zoom never shows a blank tile
      const layer = new ol.layer.Tile({ source, preload: Infinity, cacheSize: TILE_CACHE, visible: false, zIndex: 1, className: `era era-${id}` });
      layer.set('era', id);
      layer.on('postrender', (ev) => this.onLayerPost(id, ev));
      return layer;
    }

    /* A year at rest as one tile source: each tile is era A's tile with era B's tile drawn inside the changes revealed
       by year Y (the same fill + feather stroke as the live mask), composed once when the tile loads. Tiles with no
       change are era A's own bitmap; B tiles are fetched only where something changed. Panning and zooming then
       draw one layer with no per-frame masking. */
    makeYearSource(Y, A, B, st) {
      const T = this.T;
      const list = B && st ? st.all.filter((c) => c.y <= Y && c.y < st.yB) : [];
      const src = new ol.source.TileImage({
        projection: this.proj, tileGrid: this.grid, tilePixelRatio: this.tilePR, transition: reduced() ? 0 : ZOOM.TILE_FADE_MS, wrapX: false,
        tileUrlFunction: (tc) => (tc ? `${Y}/${tc[0]}/${tc[1]}/${tc[2]}` : undefined),
        tileLoadFunction: (tile) => {
          const f = this.fileOf(tile.getTileCoord()), dz = f.dz, x = f.x, y = f.y, hd = f.hd;
          const r = Math.pow(2, this.maxZ - dz), lvl = this.artLevel(dz, hd);
          const x0 = x * T * r, y0 = y * T * r, x1 = x0 + T * r, y1 = y0 + T * r, m = 3 * r;
          const hits = [];
          for (const c of list) {
            const b = this.geomOf(c, lvl).bbox;
            if (b[2] >= x0 - m && b[0] <= x1 + m && b[3] >= y0 - m && b[1] <= y1 + m) hits.push(c);
          }
          const pa = this.eraTile(A, dz, x, y, hd);
          // keyed by the changes inside the tile, so years that reveal the same things share the composed tile
          const p = !hits.length ? pa : this.cached(`${A}+${B}|${hd ? 'hd' : ''}${dz}/${x}_${y}|${sigOf(hits)}`,
            () => Promise.all([pa, this.eraTile(B, dz, x, y, hd).catch(() => null)]).then(([ia, ib]) => {
              if (!ib) return ia;
              const cv = this.composeCanvas(), cx = cv.getContext('2d');
              const mk = this.composeCanvas(1), mx = mk.getContext('2d');
              mx.setTransform(1, 0, 0, 1, 0, 0);
              mx.globalCompositeOperation = 'source-over';
              mx.clearRect(0, 0, T, T);
              mx.setTransform(1 / r, 0, 0, 1 / r, -x0 / r, -y0 / r);
              mx.fillStyle = mx.strokeStyle = '#000';
              mx.lineWidth = 2 * r;
              mx.lineJoin = 'round';
              hits.forEach((c) => { const g = this.geomOf(c, lvl); mx.fill(g.path); mx.stroke(g.path); });
              mx.setTransform(1, 0, 0, 1, 0, 0);
              mx.globalCompositeOperation = 'source-in';
              mx.drawImage(ib, 0, 0);
              cx.setTransform(1, 0, 0, 1, 0, 0);
              cx.globalCompositeOperation = 'source-over';
              cx.clearRect(0, 0, T, T);
              cx.drawImage(ia, 0, 0);
              cx.drawImage(mk, 0, 0);
              return cv.transferToImageBitmap ? cv.transferToImageBitmap() : this.copyCanvas(cv);
            }));
          fillTile(tile, p, () => tile.load(), this.batchOf(src));
        }
      });
      src.set('year', Y);
      return src;
    }

    /* ------------------------------------------------------------------ zoom pre-rendering
       When the view rests, the tiles of the next finer level for the whole view are fetched and decoded into the bitmap
       cache, and the level after that is fetched (not decoded) for the middle of the view. A scroll in then finds its
       tiles ready and lands straight on the sharp level. Moving the map cancels what is left. */
    cancelPrefetch() {
      clearTimeout(this._pfT);
      if (this._pf) { this._pf.dead = true; if (this._pf.ac) this._pf.ac.abort(); this._pf = null; }
    }

    schedulePrefetch() {
      this.cancelPrefetch();
      this._pfT = setTimeout(() => this.prefetchZoom(), 250);
    }

    prefetchZoom() {
      const sz = this.map.getSize(), res = this.view.getResolution();
      if (!sz || !res || this.busy() || this._zooming || this.view.getAnimating()) return;
      const job = (this._pf = { dead: false, ac: window.AbortController ? new AbortController() : null });
      const ve = this.view.calculateExtent(sz), g = this.grid;
      // only the artwork: the view may extend into the sea margin, where there are no tiles
      const ext = [Math.max(ve[0], 0), Math.max(ve[1], -this.H), Math.min(ve[2], this.W), Math.min(ve[3], 0)];
      if (ext[0] >= ext[2] || ext[1] >= ext[3]) return;
      const z0 = g.getZForResolution(res, 0), zMax = g.getMaxZoom();
      const eras = [this.A, this.B].filter(Boolean);
      const T = this.T, Y = this.Y;
      const changes = this.B && this.st ? this.st.all.filter((c) => c.y <= Y && c.bbox) : [];
      const needsB = (f) => {
        const r = Math.pow(2, this.maxZ - f.dz), x0 = f.x * T * r, y0 = f.y * T * r, x1 = x0 + T * r, y1 = y0 + T * r;
        return changes.some((c) => c.bbox[2] >= x0 && c.bbox[0] <= x1 && c.bbox[3] >= y0 && c.bbox[1] <= y1);
      };
      const tasks = [];
      const add = (z, e, decode) => {
        if (z > zMax) return;
        g.forEachTileCoord(e, z, (tc) => {
          const f = this.fileOf(tc);
          eras.forEach((era) => {
            if (era === this.B && !needsB(f)) return;
            tasks.push({ era, f, decode });
          });
        });
      };
      add(z0 + 1, ext, true);
      const cx = (ve[0] + ve[2]) / 2, cy = (ve[1] + ve[3]) / 2, hw = (ve[2] - ve[0]) / 4, hh = (ve[3] - ve[1]) / 4;
      const mid = [Math.max(cx - hw, 0), Math.max(cy - hh, -this.H), Math.min(cx + hw, this.W), Math.min(cy + hh, 0)];
      if (mid[0] < mid[2] && mid[1] < mid[3]) add(z0 + 2, mid, false);
      if (tasks.length > 400) tasks.length = 400;
      let i = 0;
      const next = () => {
        if (job.dead || i >= tasks.length) return Promise.resolve();
        const t = tasks[i++], f = t.f;
        const p = t.decode ? this.eraTile(t.era, f.dz, f.x, f.y, f.hd)
          : fetch(this.tileUrl(t.era, f.dz, f.x, f.y, f.hd), { signal: job.ac && job.ac.signal, priority: 'low' }).then((r) => r.arrayBuffer());
        return p.then(next, next);
      };
      for (let k = 0; k < 6; k++) next();
    }

    batchOf(src) {
      const bt = tileBatch(src);
      if (!bt.onFlush) bt.onFlush = () => this.map.render();
      return bt;
    }

    composeCanvas(i) {
      this._cc = this._cc || [];
      const k = i || 0;
      if (!this._cc[k]) {
        this._cc[k] = window.OffscreenCanvas ? new OffscreenCanvas(this.T, this.T) : Object.assign(document.createElement('canvas'), { width: this.T, height: this.T });
      }
      return this._cc[k];
    }

    copyCanvas(cv) {
      const c = document.createElement('canvas');
      c.width = cv.width; c.height = cv.height;
      c.getContext('2d').drawImage(cv, 0, 0);
      return c;
    }

    /* ------------------------------------------------------------------ zoom input */
    wireZoom() {
      const vp = this.map.getViewport();
      vp.addEventListener('wheel', (e) => this.onWheel(e), { passive: false });
      // Safari reports trackpad pinch as gesture events with a running scale
      vp.addEventListener('gesturestart', (e) => { e.preventDefault(); this._gs = e.scale || 1; }, { passive: false });
      vp.addEventListener('gesturechange', (e) => {
        e.preventDefault();
        const s = e.scale || 1, r = s / (this._gs || 1);
        this._gs = s;
        if (r > 0) this.zoomAround(Math.log2(r) * ZOOM.SAFARI_PINCH, e.clientX, e.clientY, false);
      }, { passive: false });
      vp.addEventListener('gestureend', (e) => { e.preventDefault(); this._gs = null; }, { passive: false });
    }

    onWheel(e) {
      e.preventDefault();
      let dy = e.deltaY;
      if (e.deltaMode === 1) dy *= 16; else if (e.deltaMode === 2) dy *= 400;
      if (!dy) return;
      const pinch = e.ctrlKey;
      const d = -dy * (pinch ? ZOOM.PINCH_DOUBLINGS_PER_PX : ZOOM.WHEEL_DOUBLINGS_PER_PX);
      const notch = !pinch && (e.deltaMode !== 0 || Math.abs(dy) >= ZOOM.NOTCH_PX);
      this.zoomAround(d, e.clientX, e.clientY, notch);
    }

    /* zoom by d doublings (+ = in) keeping the point under the cursor fixed */
    zoomAround(d, cx, cy, smooth) {
      const v = this.view;
      if (!this._zooming) {
        if (v.getAnimating()) v.cancelAnimations();
        v.beginInteraction();
        this._zooming = true;
        if (this.o.onUserMove) this.o.onUserMove();
      }
      if (!this._vpRect) this._vpRect = this.map.getViewport().getBoundingClientRect();
      this._zAnchor = [cx - this._vpRect.left, cy - this._vpRect.top];
      clearTimeout(this._zEnd);
      this._zEnd = setTimeout(() => this.endZoom(), ZOOM.END_MS + (smooth ? ZOOM.NOTCH_MS : 0));
      if (smooth && !reduced()) {
        this._zq = (this._zq || 0) + d;
        if (!this._zRaf) {
          let last = performance.now();
          const step = (t) => {
            const f = 1 - Math.exp(-Math.max(1, t - last) / (ZOOM.NOTCH_MS / 3));
            last = t;
            const dd = Math.abs(this._zq) < 0.002 ? this._zq : this._zq * f;
            this._zq -= dd;
            this.applyZoom(dd, this._zAnchor);
            this._zRaf = this._zq ? requestAnimationFrame(step) : null;
          };
          this._zRaf = requestAnimationFrame(step);
        }
      } else {
        this.applyZoom(d, this._zAnchor);
      }
    }

    applyZoom(d, px) {
      if (!d) return;
      const v = this.view, res = v.getResolution(), c = v.getCenter(), sz = this.map.getSize();
      if (!res || !c || !sz) return;
      // clamp before applying: nothing overshoots the zoom limits, so nothing springs back when the gesture ends
      const target = clamp(res * Math.pow(2, -d), this.minRes, this.maxRes);
      if (Math.abs(target - res) < 1e-9) return;
      const anchor = [c[0] + (px[0] - sz[0] / 2) * res, c[1] - (px[1] - sz[1] / 2) * res];
      v.adjustResolution(target / res, anchor);
    }

    endZoom() {
      if (this._zRaf) { this._zEnd = setTimeout(() => this.endZoom(), 40); return; }
      this._zooming = false;
      this._vpRect = null;
      // no snapping to whole zoom levels: only an overshoot past the zoom limits eases back
      this.view.endInteraction(ZOOM.BUTTON_MS);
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
      // the grid level OpenLayers draws for this resolution (nearest), then the art of that level's files
      const z = this.grid.getZForResolution(res || this.view.getResolution(), 0);
      const f = this.fileOf([z, 0, 0]);
      return this.artLevel(f.dz, f.hd);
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
      // landscape narrower than the 16:9 art: allow a full-width fit (the page background is sea)
      return sz[0] / sz[1] < 1.2 ? Math.min(contain, (this.W * 0.86) / sz[0]) : Math.min(contain, this.W / sz[0]);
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
      // fit the island (not the sea and Johor around it) into the free area between the panels
      if (sz[0] / sz[1] >= 1.2) return this.fitTarget([this.W * 0.02, this.H * 0.2, this.W * 0.98, this.H * 0.86]);
      // portrait: the island is wide, so let Tuas and Changi run a little off the sides for a bigger picture
      return this.fitTarget([this.W * 0.1, this.H * 0.24, this.W * 0.9, this.H * 0.8]);
    }
    home(dur) { return this.flyTo(this.homeTarget(), dur); }

    zoomBy(f) {
      // repeated presses add up from where the running zoom is heading, not from its half-way point
      const v = this.view;
      const base = v.getAnimating() && this._zTarget ? this._zTarget : v.getResolution();
      const target = (this._zTarget = clamp(base / f, this.minRes, this.maxRes));
      v.cancelAnimations();
      v.animate({ resolution: target, duration: reduced() ? 0 : ZOOM.BUTTON_MS }, () => { if (this._zTarget === target) this._zTarget = null; });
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
      // a failed fetch is not cached: the next call retries
      if (!this._index) this._index = fetchJSON(this.chBase + 'index.json').catch((e) => { this._index = null; throw e; });
      return this._index;
    }

    loadStep(A, B) {
      const key = `${A}_${B}`;
      if (this.steps[key]) return this.steps[key];
      // change years between two timeline stops (2031-2038 in the far step) play with the next stop
      const snap = (y) => { for (const q of this.years) if (q.y >= y) return q.y; return this.years[this.years.length - 1].y; };
      const sp = this.loadIndex().then((ix) => fetchJSON(this.chBase + ix.steps[key].step)).then((s) => {
        const st = { key, A, B, yA: this.eraYear(A), yB: this.eraYear(B), all: [], byId: {}, coast: {} };
        const add = (c) => { st.all.push(c); st.byId[c.kind + ':' + c.id] = c; };
        s.land.forEach((l) => {
          const c = { kind: 'land', id: l.id, y: snap(l.y), yr: l.y, ha: l.ha, polys: l.rings, path: pathOf(l.rings), bbox: l.bbox,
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
        s.loss.forEach((l, k) => add({ kind: 'loss', id: 'loss' + k, y: snap(l.y), path: pathOf(l.rings), polys: l.rings,
          bbox: bboxOf(l.rings), area: areaOf(l.rings) }));
        Object.keys(s.coast).forEach((y) => (st.coast[y] = linesPath(s.coast[y])));
        const item = (kind, it) => {
          const c = { kind, id: it.id, name: it.name, y: snap(it.y), yr: it.yr || it.y, tier: it.tier, polys: it.sil, bbox: it.bbox,
            anchor: it.anchor, plan: !!it.plan, cat: it.cat, paths: {} };
          c.area = areaOf(it.sil);
          add(c);
        };
        s.add.forEach((it) => item('add', it));
        s.rem.forEach((it) => item('rem', it));
        return st;
      }).catch((e) => {
        // a missing or failed step file must not wedge stepping: callers treat null as "no changes", and a later call retries
        console.warn('change data', key, e);
        if (this.steps[key] === sp) delete this.steps[key];
        return null;
      });
      this.steps[key] = sp;
      return sp;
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
                name: `${ZON_LABELS[q.from] || (d.labels || {})[q.from] || q.from} → ${ZON_LABELS[q.to] || (d.labels || {})[q.to] || q.to}`
              };
            });
            resolve({ key, A, B, meta: d, caps, palette: d.palette || {}, accent: d.palette_accent || d.palette || {},
              labels: Object.assign({}, d.labels || {}, ZON_LABELS), labelsLong: d.labels_long || {}, plans: d.plans || [], provisional: !!d.provisional });
          };
          img.onerror = () => resolve(null);
          img.src = this.chBase + (d.field && d.field.file);
        }));
      }).catch(() => null);
      const zp = this.zcache[key].catch((e) => {
        console.warn('zoning data', key, e);
        if (this.zcache[key] === zp) delete this.zcache[key];
        return null;
      });
      this.zcache[key] = zp;
      return zp;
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
      this._yearGen = (this._yearGen || 0) + 1;   // a skipped pre-roll must not jump over this newer year
      this.finish();
      const { A, B } = this.erasFor(Y);
      this.Y = Y;
      this.A = A;
      this.B = B;
      this.cancelComp();
      this._animTok = null;
      this.useComp = false;          // live layers until the year's composite has loaded (scheduleComp)
      this.compHidden = false;
      this.applyLayers();
      this.st = null;
      this._stMissing = false;
      if (B) {
        const st = await this.loadStep(A, B);
        if (this.Y !== Y) return;
        this.st = st;
        this._stMissing = !st;         // change data failed to load: the composite shows era A alone
        if (st) {
          if (this.isMP(this.eraYear(B))) this.loadZoning(A, B);
          if (this.nextYear(Y) === this.eraYear(B)) this.loadPixels(st);
        }
        this.prefetchNext(Y, B);
      }
      const mp = this.mpPairFor(Y);
      this.zon = mp ? await this.loadZoning(mp.A, mp.B) : null;
      if (this.Y !== Y) return;
      if (this.showChanges) await this.buildOverlay();
      if (this.cmp) { const x = this.cmp.x; this.cmp = null; this.setCompare(true, x); }
      this.map.render();
      this.scheduleComp();
      if (this.o.onState) this.o.onState();
    }

    /* Layers. At rest the year is the composite layer alone. While something animates (a step, a replay) or the
       year has just changed, era A and era B are drawn live on top (B masked per frame); the composite stays
       underneath so nothing is ever blank, and takes over once its tiles for the view have rendered. */
    applyLayers() {
      const live = !this.useComp;
      const pend = (this._pend = this._pend || new Map());
      const hasComp = !!this.comp.getSource();
      this.eraList.forEach((e) => {
        const l = this.layers[e];
        const base = live && (e === this.A || e === this.B);
        const vis = base || !!(this.cmp && this.cmp.era === e);
        if (vis && !l.getVisible() && hasComp && !reduced()) { l.setOpacity(0); pend.set(l, performance.now()); }
        if (!vis && pend.has(l)) { pend.delete(l); l.setOpacity(1); }
        l.setVisible(vis);
        l.setZIndex(base ? (e === this.A ? 1 : 2) : 5);
      });
      // a newly shown era layer stays transparent until it has drawn its tiles (400 ms at most), and the composite
      // stays visible underneath until then: no frame of coarse leftover tiles when the live layers take over
      this.comp.setVisible(hasComp && (!this.compHidden || pend.size > 0));
      if (pend.size && !this._pendWatch) {
        this._pendWatch = true;
        const chk = () => {
          const now = performance.now();
          for (const [l, t0] of [...pend]) {
            const r = l.getRenderer();
            if (!l.getVisible() || (r && r.renderComplete) || now - t0 > 400) { l.setOpacity(1); pend.delete(l); }
          }
          if (pend.size) { this.map.once('postrender', chk); this.map.render(); return; }
          this._pendWatch = false;
          if (this.compHidden) this.comp.setVisible(false);
          this.map.render();
        };
        this.map.once('postrender', chk);
      }
      this.releaseTiles();
      const el = this.map.getTargetElement();
      if (el) el.dataset.base = this.A;
    }

    /* OL only expires a layer's tile cache while it renders, so hidden eras would keep every tile they ever loaded:
       drop the decoded tiles of eras that are neither live nor next to the live pair */
    releaseTiles() {
      const i = this.eraList.indexOf(this.A);
      const keep = new Set([this.A, this.B, this.eraList[i - 1], this.eraList[i + 2], this.cmp && this.cmp.era]);
      this.eraList.forEach((e) => {
        if (keep.has(e) || this.layers[e].getVisible()) return;
        const r = this.layers[e].getRenderer();
        const tc = r && r.getTileCache && r.getTileCache();
        if (tc && tc.getCount()) tc.clear();
      });
    }

    yearSource(Y) {
      const key = `${Y}|${this.A}|${this.B}`;
      let s = this.compSources.get(key);
      if (s) { this.compSources.delete(key); this.compSources.set(key, s); return s; }
      s = this.makeYearSource(Y, this.A, this.B, this.st);
      this.compSources.set(key, s);
      while (this.compSources.size > 3) {
        const k = this.compSources.keys().next().value, old = this.compSources.get(k);
        this.compSources.delete(k);
        if (old !== this.comp.getSource()) old.dispose();
      }
      return s;
    }

    busy() { return !!(this.anim || (this.replays && this.replays.some((r) => performance.now() - r.t0 < r.dur))); }

    /* a pending swap to the composite is cancelled by anything that needs the live layers (generation token) */
    cancelComp() {
      clearTimeout(this._compT);
      this._cg = (this._cg || 0) + 1;
    }

    scheduleComp(ms) {
      this.cancelComp();
      const Y = this.Y, g = this._cg;
      this._compT = setTimeout(() => {
        if (g !== this._cg || this.Y !== Y || this.busy() || (this.B && !this.st && !this._stMissing)) return;
        const src = this.yearSource(Y);
        if (this.comp.getSource() !== src) this.comp.setSource(src);
        this.compHidden = false;
        this.applyLayers();
        const swap = () => {
          if (g !== this._cg || this.Y !== Y || this.busy() || this.comp.getSource() !== src) return;
          this.useComp = true;
          this.applyLayers();
          this.map.render();
          this.schedulePrefetch();
        };
        this.map.once('rendercomplete', swap);
        this.map.render();
      }, ms == null ? 220 : ms);
    }

    goLive() {
      this.cancelComp();
      if (!this.useComp && !this.compHidden) return;
      this.useComp = false;
      this.compHidden = false;
      this.applyLayers();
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

    /* within two steps of an era boundary, fetch the next pair's change data at idle, so the first year of the next
       era (during play or stepping) does not wait for its files in series */
    prefetchNext(Y, B) {
      const iY = this.years.findIndex((q) => q.y === Y), iB = this.years.findIndex((q) => q.y === this.eraYear(B));
      const nB = this.eraList[this.eraList.indexOf(B) + 1];
      if (!nB || iY < 0 || iB < 0 || iB - iY > 2) return;
      const go = () => {
        if (this.Y !== Y) return;
        this.loadStep(B, nB);
        if (this.isMP(this.eraYear(nB))) this.loadZoning(B, nB);
      };
      if (window.requestIdleCallback) requestIdleCallback(go, { timeout: 1500 }); else setTimeout(go, 300);
    }

    /* ------------------------------------------------------------------ animation of one year step */
    finish() {
      // a step still in its pre-roll (loading data / tiles) stops at its next await, then jumps to its end year
      if (this._stepJob) { this._stepJob.skip = true; this._stepJob = null; }
      if (this.anim) { const a = this.anim; this.anim = null; if (a.done) a.done(true); }
    }

    skip() { this.finish(); }

    waitTiles(ms) {
      return new Promise((resolve) => {
        let done = false;
        const fin = (ev) => { if (!done) { done = true; this.map.un('rendercomplete', fin); resolve(!!ev); } };
        this.map.once('rendercomplete', fin);
        setTimeout(() => fin(null), ms);
        this.map.render();
      });
    }

    /* animate from year y0 to the adjacent year y1 (either direction). opts.focus = {items, rem, boxes}: only these
       changes get the hologram treatment (story mode). Resolves when done or skipped. */
    async animateStep(y0, y1, opts) {
      opts = opts || {};
      this.finish();
      const job = (this._stepJob = { gen: this._yearGen });
      const live = () => this._stepJob === job;
      const bail = async () => { if (job.skip && job.gen === this._yearGen) await this.setYear(y1); return false; };
      const fwd = y1 > y0;
      const yc = fwd ? y1 : y0;                 // the year whose changes play
      const { A, B } = this.erasFor(yc - 1 < this.years[0].y ? yc : this.prevYear(yc));
      // the pair that holds year yc's changes: base A, incoming B (yc in (yA, yB])
      const st = B ? await this.loadStep(A, B) : null;
      if (!live()) return bail();
      if (!st || yc > st.yB || yc <= st.yA) { await this.setYear(y1); return true; }
      const mp = yc === st.yB && this.isMP(yc);
      const [zon] = await Promise.all([mp ? this.loadZoning(A, B) : null, yc === st.yB ? this.loadPixels(st) : null]);
      if (!live()) return bail();
      // lay out the layers: base A, B masked by the animation
      this.Y = fwd ? y0 : y1;
      this.A = A; this.B = B; this.st = st;
      this.cancelComp();
      this.useComp = false;
      this.compHidden = false;
      this.applyLayers();
      this.map.render();
      const loaded = await this.waitTiles(fwd ? 700 : 1400);
      if (!live()) return bail();
      this._stepJob = null;
      this.cancelComp();
      this.useComp = false;
      // once the live layers have loaded, stop drawing the composite underneath for the rest of the animation
      const tok = (this._animTok = {});
      const hideComp = () => { if (this._animTok === tok) { this.compHidden = true; this.applyLayers(); } };
      if (loaded) hideComp(); else this.map.once('rendercomplete', hideComp);
      this.applyLayers();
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
          if (this._animTok === tok) this._animTok = null;
          this.compHidden = false;
          this.setSpot(false);
          // rims and labels linger a moment after the change has settled
          if (!skipped && !R) {
            const now = performance.now();
            items.filter((it) => it.q).forEach((it) => this.fx.push({ type: 'rim', c: it.c, t0: now, t1: now + RIM, fwd }));
            labels.forEach((l) => this.fx.push({ type: 'label', x: l.it.c.cen[0], y: l.it.c.cen[1], text: l.text, t0: now - 400, t1: now + RIM + 600 }));
            if (coast && fwd) this.fx.push({ type: 'coast', path: coast, t0: now, t1: now + RIM });
            this.kick(now + RIM + 700);
          }
          this.setYear(y1).then(() => resolve(!skipped), () => resolve(false));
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
      const c = this.fxCanvas, dpr = canvasDpr();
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
        if (performance.now() < this.animUntil || this.fx.length || this.ledgerHover || (this.replays && this.replays.length)) this.raf = requestAnimationFrame(tick);
        else { this.raf = null; this.map.render(); }
      };
      this.raf = requestAnimationFrame(tick);
    }

    // the painted sea is a vertical gradient (same in every era); extend it past the art's edges so no seam shows
    seaBackdrop() {
      const fs = this.view.getResolution(), c = this.view.getCenter(), sz = this.map.getSize();
      if (!fs || !c || !sz) return;
      const t = Math.round(sz[1] / 2 + c[1] / fs), b = Math.round(sz[1] / 2 + (c[1] + this.H) / fs);
      if (t === this._seaT && b === this._seaB) return;
      this._seaT = t; this._seaB = b;
      this.map.getViewport().style.background = `linear-gradient(#3ea3ca ${t}px, #2f8cb8 ${b}px)`;
    }

    onPostRender(ev) {
      this.seaBackdrop();
      const T = this.frameT(ev.frameState);
      this.lastT = T;
      this.drawFx(T, this.frameNow(ev.frameState));
      this.frameFns.forEach((fn) => fn(T));
    }

    /* one clock per frame: the layer masks and the fx canvas see the same moment, so the zoning field is computed once
       per frame (its cache hits on the second call) and the sweep fronts line up */
    frameNow(fs) {
      if (this._fIdx !== fs.index) { this._fIdx = fs.index; this._fNow = performance.now(); }
      return this._fNow;
    }

    devT(ev) {
      const T = this.frameT(ev.frameState);
      const a = ol.render.getRenderPixel(ev, [T.ox, T.oy]);
      const b = ol.render.getRenderPixel(ev, [T.ox + T.s * 1000, T.oy + T.s * 1000]);
      return { T, sx: (b[0] - a[0]) / 1000, sy: (b[1] - a[1]) / 1000, tx: a[0], ty: a[1] };
    }

    onLayerPost(id, ev) {
      const isB = !this.useComp && id === this.B, isA = !this.useComp && id === this.A;
      const isCmp = this.cmp && this.cmp.era === id;
      if (!isB && !isA && !isCmp) return;
      const ctx = ev.context, cw = ctx.canvas.width, ch = ctx.canvas.height;
      const D = this.devT(ev);
      const now = this.frameNow(ev.frameState);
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
      if (!c._idx) this.prepField(c);
      const stamp = Math.round(p * 600);
      if (c._stamp !== stamp) {
        c._stamp = stamp;
        // only pixels whose arrival value lies in the band that changed since the last frame are rewritten
        const t = p * 1.04, edge = 0.035, washW = 0.25, tp = c._tp;
        const full = tp == null || p >= 1 || c._pPrev >= 1;
        const lo = full ? 0 : Math.max(0, Math.floor((Math.min(t, tp) - washW - edge) * 254) - 1);
        const hi = full ? 254 : Math.min(254, Math.ceil((Math.max(t, tp) + edge * 1.2) * 254) + 1);
        c._tp = t; c._pPrev = p;
        const md = c._m.data, od = c._o.data, idx = c._idx, start = c._start, f = c.field;
        const col = c._col || (c._col = this.hex(this.zonAccent(c.to))), wash = c._wash || (c._wash = this.hex(this.zonColor(c.to)));
        const fr = Math.min(255, col[0] + 70), fg = Math.min(255, col[1] + 70), fb = Math.min(255, col[2] + 70);
        for (let i = start[lo], e = start[hi + 1]; i < e; i++) {
          const k = idx[i], q = k * 4, a = f[k] / 254, dt = t - a;
          md[q + 3] = Math.round(clamp(dt / edge + 0.5, 0, 1) * 255);
          if (dt > -edge && dt < edge * 1.2 && p < 1) {
            od[q] = fr; od[q + 1] = fg; od[q + 2] = fb; od[q + 3] = Math.round(255 * (1 - Math.abs(dt) / (edge * 1.2)));
          } else if (dt >= 0 && dt < washW) {
            od[q] = wash[0]; od[q + 1] = wash[1]; od[q + 2] = wash[2]; od[q + 3] = Math.round(150 * (1 - dt / washW));
          } else od[q + 3] = 0;
        }
        c._cv.getContext('2d').putImageData(c._m, 0, 0);
        c._ov.getContext('2d').putImageData(c._o, 0, 0);
      }
      const sc = c.scale;
      ctx.imageSmoothingEnabled = true;
      ctx.drawImage(mode === 'mask' ? c._cv : c._ov, c.org[0], c.org[1], w * sc, h * sc);
    }

    /* field pixels bucket-sorted by arrival value (0-254), plus persistent image buffers */
    prepField(c) {
      const w = c.fw, h = c.fh, f = c.field, n = w * h;
      const cnt = new Uint32Array(256);
      for (let k = 0; k < n; k++) if (f[k] !== 255) cnt[f[k]]++;
      const start = new Uint32Array(257);
      for (let v = 0; v < 256; v++) start[v + 1] = start[v] + (v < 255 ? cnt[v] : 0);
      const idx = new Uint32Array(start[255]), pos = start.slice(0, 256);
      for (let k = 0; k < n; k++) { const v = f[k]; if (v !== 255) idx[pos[v]++] = k; }
      c._idx = idx; c._start = start;
      c._cv = document.createElement('canvas'); c._cv.width = w; c._cv.height = h;
      c._ov = document.createElement('canvas'); c._ov.width = w; c._ov.height = h;
      c._m = c._cv.getContext('2d').createImageData(w, h);
      c._o = c._ov.getContext('2d').createImageData(w, h);
      c._tp = null;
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
        const dpr = canvasDpr(), gap = 3 * dpr, off = ((now / 60) % gap);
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
    drawFx(T, nowIn) {
      const c = this.fxCanvas, dpr = canvasDpr();
      const now = nowIn || performance.now();
      if (this.fx.length && this.fx.every((f) => now >= f.t1)) this.fx = [];
      const idle = !this.anim && !this.fx.length && !this.ledgerHover && !(this.showChanges && this.overlay);
      if (idle) {
        // nothing to draw: leave the (already clear) overlay canvas alone instead of clearing it every frame
        if (this._fxDirty) {
          const x = c.getContext('2d');
          x.setTransform(1, 0, 0, 1, 0, 0);
          x.clearRect(0, 0, c.width, c.height);
          this._fxDirty = false;
          this.flags = [];
        }
        return;
      }
      this._fxDirty = true;
      const ctx = c.getContext('2d');
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.clearRect(0, 0, c.width, c.height);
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
        } else if (f.type === 'area') {
          const al = clamp(Math.min(1, (now - f.t0) / 300, (f.t1 - now) / 900), 0, 1);
          ctx.globalAlpha = al;
          ctx.fillStyle = 'rgba(255,94,87,0.22)';
          ctx.fill(f.path, 'evenodd');
          this.glowStroke(ctx, px, f.path, HOLO_EDGE, 2.4);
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
        this.goLive();
        setTimeout(() => this.scheduleComp(0), 1600);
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
        // a district or site outline (no anchor): tint the whole area and hold it longer, a thin edge alone is lost
        if (!it.anchor) this.fx.push({ type: 'area', path: g.path, t0: now, t1: now + 5200 });
        else this.fx.push({ type: 'glow', path: g.path, t0: now, t1: now + 3200 });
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
      const pats = {};
      const pat = (col) => {
        if (pats[col]) return pats[col];
        const p = ctx.createPattern(this.hatch(col), 'repeat');
        if (p.setTransform) p.setTransform(new DOMMatrix().scale(px(1)));
        return (pats[col] = p);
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
      return { title: `Zoning MP${z.A} → MP${z.B}`, A: z.A, B: z.B, rows, z, provisional: z.provisional };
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
      if (this.cmp && this.cmp.x !== xFrac && this.cmp.era) { this.cmp.x = xFrac; this.map.render(); return; }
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

  LandMap.ZOOM = ZOOM;
  window.LandMap = LandMap;
})();
