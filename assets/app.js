/* Singapore, Moving Day: UI around LandMap.
   Scrub mode (default): the year is the control; stepping and playing never move the camera.
   Story mode: clicking an event flies to it and tells its story; "Back to your view" returns the camera. */
(function () {
  'use strict';
  const $ = (s) => document.querySelector(s);
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  const PLAN = '#5F86AE', HOLO = '#FF5E57';
  const RM = window.matchMedia('(prefers-reduced-motion: reduce)');
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

  const CAT = {
    landmark_open: { ic: '🏛️', name: 'Landmark opens', g: 'landmarks', col: '#C9643E' },
    transport: { ic: '🚆', name: 'Transport', g: 'transport', col: '#2F6FC6' },
    housing: { ic: '🏘️', name: 'Homes', g: 'homes', col: '#D9862B' },
    reclamation: { ic: '🏝️', name: 'New land', g: 'land', col: '#B85C1E' },
    port_airport: { ic: '🚢', name: 'Port & airport', g: 'land', col: '#4F6E8C' },
    zoning_plan: { ic: '🗺️', name: 'Zoning & plans', g: 'plans', col: '#7A55B0' },
    announcement: { ic: '📣', name: 'Announcement', g: 'plans', col: '#7A55B0' },
    nature: { ic: '🌳', name: 'Nature', g: 'nature', col: '#2E8B4E' },
    utility: { ic: '⚡', name: 'Utilities', g: 'utility', col: '#5B6B7C' },
    demolition_closure: { ic: '🚧', name: 'Closed or demolished', g: 'lost', col: '#8A5A44' }
  };
  const FILT = [['all', 'All', '✦'], ['landmarks', 'Landmarks', '🏛️'], ['transport', 'Transport', '🚆'], ['homes', 'Homes', '🏘️'],
    ['land', 'Land & port', '🏝️'], ['plans', 'Plans', '🗺️'], ['nature', 'Nature', '🌳'], ['utility', 'Utilities', '⚡'], ['lost', 'Lost', '🚧']];
  const HA_FMT = new Intl.NumberFormat('en-GB', { maximumFractionDigits: 0 });   // built once; toLocaleString rebuilds it per call
  const haFmt = (v) => HA_FMT.format(Math.round(v));
  const LEGEND = [['Homes', '#F7D58B'], ['Offices & shops', '#9CC3EE'], ['Industry', '#C9B3E6'], ['Port & airport', '#C3CBD6'],
    ['Schools & civic', '#F3A9B4'], ['Defence', '#B9BF92'], ['Reserve (undecided)', '#FBFAF5', 'hatch'], ['Parks & nature', '#9AD07A'],
    ['Sports & golf', '#BEDD7A'], ['Farms', '#DCD58A'], ['Cemetery', '#AFC39C'], ['Utilities', '#D8CFC0'],
    ['Roads & rail', '#F4EAD3'], ['Water', '#5DB5DA'], ['Planned land / white model = plan', '#EAF5FB', 'plan']];
  const CHG_LEGEND = '<span class="key-sep"></span>' +
    `<span class="lg chg"><span class="sw" style="background:rgba(255,94,87,.35);border-color:${HOLO}"></span>About to change (red hologram)</span>` +
    '<span class="lg chg"><span class="sw" style="background:repeating-linear-gradient(45deg,rgba(244,205,130,.6) 0 2px,#A9741F 2px 3.5px);border-color:#A9741F"></span>Land added</span>' +
    '<span class="lg chg"><span class="sw" style="background:#fff;border:2px solid #0E9C8F"></span>New landmark</span>' +
    '<span class="lg chg"><span class="sw" style="background:#fff;border:2px dashed #5E6672"></span>Demolished / gone</span>' +
    '<span class="lg chg"><span class="sw" style="background:repeating-linear-gradient(45deg,#fff 0 2px,#EE9B2F 2px 3.5px);border:2px dotted #8D69C4"></span>Zoning changed (new use solid, old use dotted)</span>';
  const BAND_TIER = { island: 1, district: 2, local: 3 };
  const NARROW = window.matchMedia('(max-width: 719px)');   // no forced layout on every slider move
  const narrow = () => NARROW.matches;

  const store = { get: (k) => { try { return localStorage.getItem('sgmap.' + k); } catch (e) { return null; } },
    set: (k, v) => { try { localStorage.setItem('sgmap.' + k, v); } catch (e) { /* private mode */ } } };
  const S = { mode: 'scrub', Y: 2003, shown: 2003, target: 2003, k: null, filt: 'all', open: false, playing: false,
    changes: false, compare: false, keyOpen: false, earlier: false, returnView: null, min: store.get('dockMin') === '1' };
  let ALL = [], VIEWS = null, map = null, GEOM = null, seq = 0;

  /* ---------------------------------------------------------------- boot */
  async function boot() {
    const [events, views, manifest] = await Promise.all(['data/events.json', 'data/views.json', 'tiles/manifest.json']
      .map((u) => fetch(u).then((r) => { if (!r.ok) throw new Error(u); return r.json(); })));
    VIEWS = views;
    ALL = events.map((e, k) => Object.assign(e, { k }));
    map = new window.LandMap({ target: 'map', fxCanvas: $('#fx'), manifest, views, tilesBase: 'tiles/',
      changesBase: 'data/changes/', padding, onState: () => { renderLedger(); updateKeyHead(); flagKey = ''; syncCompare(); } });
    window.__sgmap = map;
    map.onFrame(onFrame);
    map.map.on('moveend', onMoveEnd);
    views.presets.forEach((p) => {
      const o = document.createElement('option');
      o.value = p.id; o.textContent = p.label;
      $('#places').appendChild(o);
    });
    const sc = $('#scrubber');
    sc.max = String(views.years.length - 1);
    $('#ticks').innerHTML = views.years.map((y, i) => (y.mp || i === views.years.length - 1
      ? `<span style="left:${(i / (views.years.length - 1)) * 100}%" class="${y.mp ? 'mp' : ''}">${y.y > 2030 ? "’40s+" : "’" + String(y.y).slice(2)}</span>` : '')).join('');
    wire();
    map.flyTo(map.homeTarget(), 0);
    const h = parseHash();
    if (h.event != null) {
      await setYearInstant(ALL[h.event].ys);
      openStory(h.event, { instant: true, fromHash: true });
    } else {
      await setYearInstant(h.year != null ? h.year : views.years[0].y);
      renderAll();
      map.flyTo(map.homeTarget(), 0);   // again, now that the dock has its real height
    }
    new ResizeObserver(() => document.documentElement.style.setProperty('--card-h', $('#card').offsetHeight + 'px')).observe($('#card'));
    const ro = new ResizeObserver(invalidatePanels);
    ['#menu', '#key', '#card', '#zoomctl'].forEach((q) => $(q) && ro.observe($(q)));
    window.addEventListener('resize', invalidatePanels);
  }

  function parseHash() {
    const out = {};
    const m = /(?:^|[#&])event=([^&]+)/.exec(location.hash);
    if (m) {
      let id = m[1];
      try { id = decodeURIComponent(id); } catch (err) { /* keep the raw id */ }
      const e = ALL.find((x) => x.id === id);
      if (e) out.event = e.k;
    }
    const y = /(?:^|[#&])year=(\d{4})/.exec(location.hash);
    if (y && VIEWS.years.some((q) => q.y === +y[1])) out.year = +y[1];
    return out;
  }

  function setHash(push) {
    const h = S.mode === 'story' && S.k != null ? '#event=' + encodeURIComponent(ALL[S.k].id) : '#year=' + S.Y;
    if (location.hash !== h) history[push ? 'pushState' : 'replaceState'](null, '', h);
  }

  /* the free part of the screen, for fitting and flying (panels stay where they are; the camera frames around them) */
  function padding() {
    const menu = $('#menu'), key = $('#key'), card = $('#card');
    const kb = key.getBoundingClientRect().bottom, cb = card.offsetHeight;
    if (narrow()) return { l: 0, r: 0, t: kb + 16, b: cb + 20 };
    return { l: S.open ? menu.offsetWidth + 24 : 0, r: 0, t: Math.max(64, kb + 12), b: cb + 28 };
  }

  const yearMeta = (y) => VIEWS.years.find((q) => q.y === y) || { y, label: String(y) };
  const yearLabel = (y) => yearMeta(y).label;
  const yIdx = (y) => VIEWS.years.findIndex((q) => q.y === y);

  /* ---------------------------------------------------------------- year state (scrub mode) */
  async function setYearInstant(y) {
    seq++;
    map.finish();
    S.Y = S.shown = S.target = y;
    await map.setYear(y);
    renderAll();
  }

  /* animate year by year towards S.target (one runner at a time; repeated presses skip ahead) */
  let runP = null;
  function runToTarget() {
    if (runP) {
      if (Math.abs(yIdx(S.target) - yIdx(S.shown)) > 1) map.finish();
      return runP;
    }
    if (S.mode !== 'scrub' || S.shown === S.target) return Promise.resolve();
    // runP is cleared in the same microtask as the loop's last check (no gap where a new target could be dropped)
    runP = (async () => {
      try {
        while (S.mode === 'scrub' && S.shown !== S.target) {
          const from = S.shown, i0 = yIdx(from), i1 = yIdx(S.target);
          const nxt = VIEWS.years[i0 + (i1 > i0 ? 1 : -1)].y;
          S.Y = nxt;
          renderAll();
          await map.animateStep(from, nxt);
          // reset under us (instant jump, drag, story): re-plan from the new S.shown / S.target
          if (S.shown !== from || map.Y !== nxt) continue;
          S.shown = nxt;
          if (S.target === nxt) S.Y = nxt;
          renderAll();
          setHash();
        }
      } finally { runP = null; }
    })();
    return runP;
  }

  function stepYear(d) {
    exitStory();
    const i = yIdx(S.target) + d;
    if (i < 0 || i >= VIEWS.years.length) return;
    stopPlay();
    S.target = VIEWS.years[i].y;
    S.Y = S.target;
    setHash();
    runToTarget();
  }

  /* jump straight to a year, then animate its last step (scrubber release, year strip) */
  async function jumpYear(y, dirHint) {
    exitStory();
    stopPlay();
    const i = yIdx(y);
    const from = dirHint < 0 ? VIEWS.years[i + 1] : VIEWS.years[i - 1];
    if (!from) { await setYearInstant(y); setHash(); return; }
    await setYearInstant(from.y);
    S.target = y;
    S.Y = y;
    setHash();
    runToTarget();
  }

  function stopPlay() {
    if (S.playing) { S.playing = false; renderCardCtl(); }
  }

  async function play() {
    if (S.playing) { stopPlay(); return; }
    exitStory();
    if (yIdx(S.target) >= VIEWS.years.length - 1) await setYearInstant(VIEWS.years[0].y);
    S.playing = true;
    renderCardCtl();
    const my = ++seq;
    while (S.playing && my === seq) {
      const i = yIdx(S.shown);
      if (i >= VIEWS.years.length - 1) break;
      const nxt = VIEWS.years[i + 1];
      const t0 = performance.now();
      S.target = S.Y = nxt.y;
      await runToTarget();
      if (!S.playing || my !== seq) break;
      const pace = map.isMP(nxt.y) ? 5000 : 3000;
      await sleep(Math.max(250, pace - (performance.now() - t0)));
    }
    if (my === seq) stopPlay();
  }

  /* ---------------------------------------------------------------- story mode */
  function loadGeom() {
    if (!GEOM) {
      GEOM = fetch('data/changes/event_geom.json').then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })
        .catch(() => { GEOM = null; return {}; });
    }
    return GEOM;
  }

  function storyList() {
    const e = S.k != null ? ALL[S.k] : null;
    if (!e) return filtered();
    const pass = new Set(filtered().map((x) => x.k));
    return ALL.filter((x) => x.tier === e.tier && (pass.has(x.k) || x.k === S.k));
  }

  async function openStory(k, opts) {
    opts = opts || {};
    stopPlay();
    const e = ALL[k];
    const entering = S.mode !== 'story';
    if (entering) S.returnView = map.viewState();
    S.mode = 'story';
    S.k = k;
    const my = ++seq;
    map.finish();
    S.Y = S.shown = S.target = e.ys;
    setHash(entering && !opts.fromHash);
    renderAll();
    const all = await loadGeom();
    if (my !== seq) return;
    const g = all[e.id];
    const yPrev = map.prevYear(e.ys);
    const focus = g ? { items: new Set(g.items.map((i) => i.id)), rem: new Set(g.rem.map((i) => i.id)),
      boxes: g.patches.map((p) => p.bbox) } : { items: new Set(), rem: new Set(), boxes: [] };
    if (yPrev != null && !opts.noStep) await map.setYear(yPrev);
    if (my !== seq) return;
    const tgt = map.storyTarget(e);
    if (tgt) await map.flyTo(tgt, opts.instant ? 0 : 1300);
    if (my !== seq) return;
    if (yPrev != null && !opts.noStep) await map.animateStep(yPrev, e.ys, { focus });
    else await map.setYear(e.ys);
    if (my !== seq) return;
    if (g) map.glowEvent(g);
    else if (e.pin) map.pingAt(e.pin[0], e.pin[1]);
    renderAll();
  }

  function exitStory() {
    if (S.mode !== 'story') return;
    seq++;                                    // a pending openStory (geometry load, fly, step) stops at its next check
    map.view.cancelAnimations();              // "the camera stays where it is"
    map.finish();
    S.mode = 'scrub';
    S.k = null;
    S.shown = S.target = S.Y;
    if (map.Y !== S.Y) map.setYear(S.Y);      // openStory may have left the map on the year before the event
    renderAll();
  }

  function backToView() {
    const v = S.returnView;
    exitStory();
    setHash();
    if (v) map.flyTo(v, 1100);
  }

  function storyStep(d) {
    const L = storyList();
    const i = L.findIndex((x) => x.k === S.k);
    const n = L[i + d];
    if (n) openStory(n.k);
  }

  /* ---------------------------------------------------------------- filtering / in view */
  function filtered() {
    return S.filt === 'all' ? ALL : ALL.filter((e) => (CAT[e.c] || {}).g === S.filt);
  }

  function inView(e, vb) {
    const b = e.bbox || (e.pin ? [e.pin[0], e.pin[1], e.pin[0], e.pin[1]] : null);
    if (!b) return true;     // national events without a place
    return !(b[2] < vb[0] || b[0] > vb[2] || b[3] < vb[1] || b[1] > vb[3]);
  }

  function inViewEvents(y) {
    const band = map.band(), maxTier = BAND_TIER[band];
    const vb = map.viewBox(null, 0);
    return filtered().filter((e) => e.ys === y && (BAND_TIER[e.band] || e.tier) <= maxTier && inView(e, vb));
  }

  function earlierEvents(y) {
    const band = map.band(), maxTier = BAND_TIER[band];
    const vb = map.viewBox(null, 0);
    return filtered().filter((e) => e.ys < y && (BAND_TIER[e.band] || e.tier) <= maxTier && inView(e, vb)).reverse();
  }

  /* ---------------------------------------------------------------- render */
  function renderAll() {
    renderMenu();
    renderKey();
    renderCard();
    buildPins();
    refreshYearData();
  }

  function rowHtml(x) {
    const c = CAT[x.c] || CAT.landmark_open, sel = S.mode === 'story' && x.k === S.k;
    return `<li><button type="button" class="row" data-fid="r-${x.k}" data-go="${x.k}" aria-current="${sel}">` +
      `<span class="ic${x.f ? ' plan' : ''}" style="--c:${c.col}" aria-hidden="true">${c.ic}</span>` +
      `<span class="tx"><span class="t">${esc(x.t)}</span><span class="sub">${esc(x.d || x.yl)}${x.p ? ' · ' + esc(x.p) : ''}` +
      `${x.tier === 1 ? ' · ★' : ''}${x.kind === 'policy' ? ' · policy' : ''}</span></span></button></li>`;
  }

  function renderMenu() {
    if (!map) return;
    const menu = $('#menu');
    menu.classList.toggle('closed', !S.open);
    $('#menuToggle').setAttribute('aria-expanded', String(S.open));
    const list = inViewEvents(S.Y);
    $('#menuYear').textContent = '· ' + yearLabel(S.Y);
    $('#menuCount').textContent = `${list.length}`;
    $('#menuCount').title = `${list.length} event${list.length === 1 ? '' : 's'} in view (${map.band() === 'local' ? 'street' : map.band()} zoom)`;
    document.body.classList.toggle('drawer-open', S.open);
    $('#evN').textContent = String(list.length);
    $('#evBtn').setAttribute('aria-expanded', String(S.open));
    if (!S.open) { setHTML($('#menuBody'), ''); return; }
    const af = document.activeElement && document.activeElement.dataset ? document.activeElement.dataset.fid : null;
    let h = '<div class="filters" role="group" aria-label="Filter by kind">';
    FILT.forEach(([k, name, ic]) => {
      h += `<button type="button" class="filt" data-fid="f-${k}" data-filt="${k}" aria-pressed="${k === S.filt}">${ic} ${esc(name)}</button>`;
    });
    h += '</div>';
    const band = map.band();
    h += `<div class="list-head"><span>In view · ${esc(yearLabel(S.Y))}</span><span class="band" title="Zoom level decides how much detail is listed">${band === 'island' ? 'island zoom: headline events' : band === 'district' ? 'district zoom: adds district events' : 'street zoom: all events'}</span></div>`;
    h += '<ol class="rows">';
    if (!list.length) h += `<li class="empty-row">Nothing listed here for ${esc(yearLabel(S.Y))}. Zoom in for smaller changes, or step to another year.</li>`;
    list.forEach((x) => (h += rowHtml(x)));
    const ear = earlierEvents(S.Y);
    if (ear.length) {
      h += `<li><button type="button" class="more" data-fid="earlier" data-earlier="1" aria-expanded="${S.earlier}">${S.earlier ? '▾' : '▸'} Earlier years in view (${ear.length})</button></li>`;
      if (S.earlier) {
        let last = null;
        ear.slice(0, 60).forEach((x) => {
          if (x.ys !== last) { h += `<li class="yr-sep"><button type="button" data-year="${x.ys}" title="Show the map in ${esc(yearLabel(x.ys))}">${esc(yearLabel(x.ys))}</button></li>`; last = x.ys; }
          h += rowHtml(x);
        });
      }
    }
    h += '</ol>';
    if (!setHTML($('#menuBody'), h)) return;
    if (af) {
      const el = $('#menuBody').querySelector(`[data-fid="${CSS.escape(af)}"]`);
      if (el) el.focus({ preventScroll: true });
    }
  }

  function placeLabel() {
    if (!map || !map.view.getCenter()) return 'Whole island';
    if (map.view.getResolution() > map.homeRes() * 0.55) return 'Whole island';
    const T = map.lastT, pd = padding();
    if (!T) return 'Whole island';
    const cx = ((pd.l + T.w - pd.r) / 2 - T.ox) / T.s, cy = ((pd.t + T.h - pd.b) / 2 - T.oy) / T.s;
    let best = null, bd = Infinity;
    VIEWS.presets.forEach((p) => {
      const [x, y] = map.px(p.lon, p.lat);
      const d = Math.hypot(x - cx, y - cy);
      if (d < map.metresToPx(p.width_m) * 0.6 && d < bd) { bd = d; best = p; }
    });
    return best ? best.label : 'Zoomed in';
  }

  function updateKeyHead() {
    const era = map.E[map.A] || {};
    const mp = map.isMP(S.Y) ? `MP${S.Y} arrives` : `${era.master_plan || ''} zoning`;
    const pl = placeLabel();
    if ($('#placeNow').textContent !== pl) $('#placeNow').textContent = pl;
    $('#keyHead').textContent = narrow() ? `${yearLabel(S.Y)} · ${map.isMP(S.Y) ? 'MP' + S.Y : era.master_plan || ''}` : `${yearLabel(S.Y)} · ${mp}`;
  }

  function renderKey() {
    if (!map) return;
    updateKeyHead();
    let h = LEGEND.map(([n, c, t]) => `<span class="lg"><span class="sw${t ? ' ' + t : ''}" style="background:${t === 'hatch' ? '' : c}"></span>${esc(n)}</span>`).join('');
    if (S.changes) h += CHG_LEGEND;
    $('#keyBody').innerHTML = h;
    $('#key').classList.toggle('open', S.keyOpen);
    $('#keyToggle').setAttribute('aria-expanded', String(S.keyOpen));
    $('#changesToggle').setAttribute('aria-pressed', String(S.changes));
    const tg = map.layerToggles();
    document.querySelectorAll('.tg').forEach((b) => {
      b.setAttribute('aria-pressed', String(!!tg[b.dataset.tg]));
      b.title = map.toggles ? 'Click to toggle' : `Set by the zoom level (${map.band()}); click to choose`;
    });
    $('#tgReset').hidden = !map.toggles;
    const cp = $('#compareToggle');
    cp.setAttribute('aria-pressed', String(S.compare));
    cp.disabled = S.Y === VIEWS.years[0].y && !S.compare;
    renderLedger();
  }

  function renderLedger() {
    const el = $('#ledger');
    const show = (map.isMP(S.Y) || S.changes) && map.layerToggles().zoning;
    const L = show ? map.ledger(narrow() ? 5 : 6) : null;
    if (!L || !L.rows.length) { el.hidden = true; setHTML(el, ''); return; }
    const z = L.z;
    const sw = (k) => `<span class="sw" style="background:${esc(z.accent[k] || z.palette[k] || '#ccc')}"></span>`;
    let h = `<div class="ledger-title">${esc(L.title)} <span class="muted">· in view</span></div><ul>`;
    L.rows.forEach((r) => {
      h += `<li><button type="button" class="led" data-from="${esc(r.from)}" data-to="${esc(r.to)}" title="Highlight these on the map">` +
        `${sw(r.from)}<span class="lt">${esc(z.labels[r.from] || r.from)}</span><span class="arr">→</span>${sw(r.to)}<span class="lt">${esc(z.labels[r.to] || r.to)}</span>` +
        `<span class="ha">+${haFmt(r.ha)} ha</span></button></li>`;
    });
    h += '</ul>';
    setHTML(el, h);
    el.hidden = false;
  }

  function fmtDate(e) {
    const d = e.d;
    if (d && d.length > 4) {
      const dt = new Date(d + (d.length === 7 ? '-01' : ''));
      if (!isNaN(dt)) return dt.toLocaleDateString('en-GB', d.length === 7 ? { month: 'long', year: 'numeric', timeZone: 'UTC' } : { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });
    }
    return e.yl || '';
  }

  /* year summary data (changes of the year in view), refreshed on year change and move */
  let yearData = { Y: null, list: [] }, ydSeq = 0;
  async function refreshYearData() {
    const my = ++ydSeq, Y = S.Y;
    const list = await map.changesOfYear(Y);
    if (my !== ydSeq) return;
    yearData = { Y, list };
    if (S.mode === 'scrub') renderCardBody();
    renderChevrons();
    computeStaticFlags();
    renderLedger();
  }

  function bandOK(c, band, tg) {
    if (c.kind === 'land') return tg.land && c.ha >= (band === 'island' ? 10 : band === 'district' ? 2 : 0.5);
    if (c.kind === 'zon') return tg.zoning && c.ha >= (band === 'island' ? 10 : band === 'district' ? 2 : 0.5);
    if (c.kind === 'add' || c.kind === 'rem') return (tg.buildings || (band === 'island' && c.tier === 1)) && c.tier <= BAND_TIER[band];
    return false;
  }

  function renderCard() {
    const story = S.mode === 'story' && S.k != null;
    $('#card').classList.toggle('story', story);
    $('#card').classList.toggle('min', S.min);
    $('#dockMin').setAttribute('aria-expanded', String(!S.min));
    $('#dockMin').title = S.min ? 'Show the details' : 'Hide the details';
    $('#back').hidden = !story || !S.returnView;
    const sc = $('#scrubber');
    sc.value = String(yIdx(S.Y));
    sc.setAttribute('aria-valuetext', yearLabel(S.Y));
    if (story) {
      const e = ALL[S.k], cm = CAT[e.c] || CAT.landmark_open;
      const st = $('#stamp');
      st.textContent = cm.name;
      st.style.background = e.f ? PLAN : cm.col;
      $('#cdate').textContent = fmtDate(e) + (e.f ? ' · plan' : '');
      $('#ctitle').textContent = e.t;
      $('#cline').textContent = e.s;
      let meta = `📍 ${esc(e.p || 'Singapore')} · ${e.tier === 1 ? 'headline' : e.tier === 2 ? 'district' : 'local'} event`;
      if (e.kind === 'policy') meta += ' · policy / announcement';
      const par = e.parent && ALL.find((x) => x.id === e.parent);
      if (par) meta += ` · part of “${esc(par.t)}”`;
      if (e.members && e.members.length) meta += ` · ${e.members.length} parts (zoom in to see them)`;
      if (e.src && /^https?:\/\//.test(e.src)) meta += ` · <a href="${esc(e.src)}" target="_blank" rel="noopener noreferrer">source</a>`;
      $('#cmeta').innerHTML = meta;
      setHTML($('#centries'), '');
      setHTML($('#cevents'), '');
      document.title = `${e.t} · Singapore, Moving Day`;
    } else {
      renderCardBody();
      document.title = `${yearLabel(S.Y)} · Singapore, Moving Day`;
    }
    renderCardCtl();
  }

  function renderCardBody() {
    if (S.mode !== 'scrub') return;
    const Y = S.Y, mp = map.isMP(Y), plan = Y > 2025;
    const st = $('#stamp');
    st.textContent = mp ? 'Master Plan year' : plan ? 'Planned' : 'Year';
    st.style.background = mp ? '#7A55B0' : plan ? PLAN : '#1E2B3C';
    $('#cdate').textContent = S.playing ? 'playing' : '';
    $('#ctitle').textContent = yearLabel(Y);
    const list = yearData.Y === Y ? yearData.list : [];
    const band = map.band(), tg = map.layerToggles(), vb = map.viewBox(null, 0);
    const vis = (c) => !(c.bbox[2] < vb[0] || c.bbox[0] > vb[2] || c.bbox[3] < vb[1] || c.bbox[1] > vb[3]);
    const land = list.filter((c) => c.kind === 'land');
    const lha = land.reduce((s, c) => s + c.ha, 0);
    const byPlace = {};
    land.forEach((c) => (byPlace[c.place] = (byPlace[c.place] || 0) + c.ha));
    const places = Object.keys(byPlace).sort((a, b) => byPlace[b] - byPlace[a]).filter((p) => byPlace[p] >= 3).slice(0, 2);
    const adds = list.filter((c) => c.kind === 'add' && vis(c));
    const rems = list.filter((c) => c.kind === 'rem' && vis(c));
    const zons = list.filter((c) => c.kind === 'zon');
    const parts = [];
    if (lha >= 1) parts.push(`+${haFmt(lha)} ha ${land.some((c) => c.plan) ? 'planned land' : 'reclaimed'}${places.length ? ' (' + places.join(', ') + ')' : ''}`);
    if (adds.length) parts.push(`${adds.length} new landmark${adds.length > 1 ? 's' : ''} in view`);
    if (rems.length) parts.push(`${rems.length} gone`);
    const mpPair = map.mpPairFor(Y);
    if (mp && mpPair) parts.push(`Zoning: MP${mpPair.A} → MP${mpPair.B}${zons.length ? ' · ' + zons.length + (zons.length === 1 ? ' parcel changes' : ' parcels change') : ''}`);
    else if (mpPair) parts.push(`Zoning: MP${mpPair.B} in force`);
    else parts.push('Zoning: MP2003');
    $('#cline').textContent = parts.join(' · ');
    const evs = inViewEvents(Y), nEv = evs.length;
    $('#cmeta').textContent = Y === VIEWS.years[0].y && !S.min ? 'Press play to watch the island change, or drag the year. Stepping never moves your view.' : '';
    // this year's events in view, as chips (the full list, with filters and earlier years, is in the drawer)
    const nChip = narrow() ? 6 : 3;
    let eh = evs.slice(0, nChip).map((x) => {
      const c = CAT[x.c] || CAT.landmark_open;
      return `<li><button type="button" class="evc" data-go="${x.k}" title="${esc(x.t)}"><span class="ic" style="--c:${c.col}" aria-hidden="true">${c.ic}</span><span class="t">${esc(x.t)}</span></button></li>`;
    }).join('');
    eh += `<li><button type="button" class="evc all" data-drawer="1" aria-controls="menu">${nEv > nChip ? `+${nEv - nChip} more · ` : ''}${nEv ? 'all events' : 'events list'} ›</button></li>`;
    setHTML($('#cevents'), eh);
    // entries: the changes in view, biggest first; hover pings them again
    const ent = [];
    const groups = {};
    land.filter((c) => vis(c) && bandOK(c, band, tg)).forEach((c) => {
      const g = groups[c.place] || (groups[c.place] = { c, ha: 0 });
      g.ha += c.ha;
      if (c.ha > g.c.ha) g.c = c;
    });
    Object.values(groups).sort((a, b) => b.ha - a.ha).forEach((g) => ent.push({ c: g.c, w: g.ha * 3, txt: `+${haFmt(g.ha)} ha · ${g.c.place}`, ic: '🏝️' }));
    adds.filter((c) => bandOK(c, band, tg) || band === 'local').forEach((c) => ent.push({ c, w: 200 / c.tier, txt: c.name, ic: c.plan ? '📐' : '🏗️' }));
    rems.filter((c) => bandOK(c, band, tg) || band === 'local').forEach((c) => ent.push({ c, w: 150 / c.tier, txt: `${c.name} (gone)`, ic: '🚧' }));
    if (mp) {
      zons.filter((c) => vis(c) && bandOK(c, band, tg)).slice(0, 6).forEach((c) => ent.push({ c, w: c.ha * 1.5,
        txt: `${c.name} · ${haFmt(c.ha)} ha${c.district ? ' · ' + c.district : ''}`, ic: '🗺️' }));
    }
    ent.sort((a, b) => b.w - a.w);
    const shown = ent.slice(0, narrow() ? 3 : 6);
    entryRefs = shown.map((x) => x.c);
    setHTML($('#centries'), shown.map((x, i) => `<li><button type="button" class="entry" data-entry="${i}"><span aria-hidden="true">${x.ic}</span> ${esc(x.txt)}</button></li>`).join('') +
      (ent.length > shown.length ? `<li class="entry-more">+${ent.length - shown.length} more in view</li>` : ''));
  }
  let entryRefs = [];

  function renderCardCtl() {
    const story = S.mode === 'story' && S.k != null;
    const N = VIEWS.years.length, i = yIdx(S.Y);
    if (story) {
      const L = storyList(), p = L.findIndex((x) => x.k === S.k);
      $('#prev').disabled = p <= 0;
      $('#next').disabled = p >= L.length - 1;
      $('#prev').setAttribute('aria-label', 'Previous event (same rank)');
      $('#next').setAttribute('aria-label', 'Next event (same rank)');
      $('#pos').textContent = `${p + 1} of ${L.length}${ALL[S.k].tier === 1 ? ' headlines' : ALL[S.k].tier === 2 ? ' district events' : ' local events'}`;
    } else {
      $('#prev').disabled = i <= 0;
      $('#next').disabled = i >= N - 1;
      $('#prev').setAttribute('aria-label', 'Previous year');
      $('#next').setAttribute('aria-label', 'Next year');
      $('#pos').textContent = `${i + 1} of ${N}`;
    }
    $('#play').setAttribute('aria-label', S.playing ? 'Pause' : 'Play through the years');
    $('#icPlay').hidden = S.playing;
    $('#icPause').hidden = !S.playing;
  }

  /* ---------------------------------------------------------------- pins, flags, chevrons */
  let pinEls = [];
  let pinKey = '';
  function buildPins() {
    const box = $('#pins');
    const inv = S.mode === 'story' && S.k != null ? null : inViewEvents(S.Y).filter((x) => x.pin).slice(0, 40);
    const key = inv ? 'v' + inv.map((x) => x.k).join(',') : 's' + S.k;
    if (key === pinKey && box.childElementCount === pinEls.length) { if (map && map.lastT) placePins(map.lastT); return; }
    pinKey = key;
    box.innerHTML = '';
    pinEls = [];
    if (S.mode === 'story' && S.k != null) {
      const e = ALL[S.k];
      if (e.pin) {
        const cm = CAT[e.c] || CAT.landmark_open;
        const d = document.createElement('div');
        d.className = 'pin pin-cur' + (e.f ? ' plan' : '');
        d.style.setProperty('--c', cm.col);
        d.setAttribute('aria-hidden', 'true');
        d.innerHTML = `<span class="ping"></span><span class="float"><span class="bubble">${cm.ic}</span><span class="label">${esc(e.p || e.t)}</span></span><span class="stem"></span><span class="foot"></span>`;
        box.appendChild(d);
        pinEls.push({ el: d, e, small: false });
      }
    } else {
      inv.forEach((x) => {
        const c = CAT[x.c] || CAT.landmark_open;
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'pin pin-dot' + (x.f ? ' plan' : '') + (x.tier === 1 ? ' t1' : '');
        b.setAttribute('aria-label', `${x.d || x.yl}: ${x.t}`);
        b.title = `${x.d || x.yl}: ${x.t}`;
        b.innerHTML = `<span style="background:${c.col}"></span>`;
        b.addEventListener('click', () => openStory(x.k));
        box.appendChild(b);
        pinEls.push({ el: b, e: x, small: true });
      });
    }
    if (map && map.lastT) placePins(map.lastT);
  }

  /* per-frame DOM writes: only when a value changed, and no layout reads (sizes are measured once) */
  function put(el, prop, v) {
    const c = el._st || (el._st = {});
    if (c[prop] === v) return;
    c[prop] = v;
    if (prop === 'tabIndex') el.tabIndex = v; else el.style[prop] = v;
  }
  function putXY(el, x, y) {
    // round to device pixels so sub-pixel jitter does not restyle the element every frame
    const d = window.devicePixelRatio || 1;
    put(el, 'transform', `translate(${Math.round(x * d) / d}px, ${Math.round(y * d) / d}px)`);
  }

  function placePins(T) {
    const placed = [];
    pinEls.forEach((p) => {
      const [x, y] = p.e.pin;
      const sx = x * T.s + T.ox, sy = y * T.s + T.oy;
      if (!p.small) {
        if (!p.h) { p.h = p.el.offsetHeight || 70; p.w = p.el.offsetWidth || 42; }
        const vis = !(sx < -50 || sx > T.w + 50 || sy < -80 || sy > T.h + 80);
        put(p.el, 'visibility', vis ? 'visible' : 'hidden');
        if (!vis) return;
        putXY(p.el, sx - p.w / 2, sy - p.h);
        // put the label on whichever side has room for it (measured once per pin)
        if (!p.lw) { const lb = p.el.querySelector('.label'); p.lw = (lb && lb.offsetWidth) || 150; }
        const room = T.w - 8 - (sx + p.w / 2 + 6), roomL = sx - p.w / 2 - 6 - 8;
        const flip = room < p.lw && roomL > room;
        if (p.flip !== flip) { p.flip = flip; p.el.classList.toggle('flip', flip); }
        return;
      }
      let show = sx > 0 && sx < T.w && sy > 0 && sy < T.h;
      if (show && placed.some((q) => Math.abs(q[0] - sx) < 15 && Math.abs(q[1] - sy) < 15 && Math.hypot(q[0] - sx, q[1] - sy) < 15)) show = false;
      if (show) placed.push([sx, sy]);
      put(p.el, 'visibility', show ? 'visible' : 'hidden');
      put(p.el, 'tabIndex', show ? 0 : -1);
      if (show) putXY(p.el, sx, sy);
    });
  }

  let staticFlags = [], flagKey = '', flagEls = [], flagTip = null;
  function computeStaticFlags() {
    staticFlags = [];
    if (!S.changes || !map.zon || !map.layerToggles().zoning) return;
    const band = map.band(), vb = map.viewBox(null, 0), n = band === 'island' ? 5 : band === 'district' ? 6 : 8;
    staticFlags = map.zon.caps.filter((c) => !(c.bbox[2] < vb[0] || c.bbox[0] > vb[2] || c.bbox[3] < vb[1] || c.bbox[1] > vb[3]))
      .slice(0, n).map((c) => ({ c, x: c.flag[0], y: c.flag[1], a: 1 }));
  }

  function placeFlags(T) {
    const list = map.anim ? map.flags : staticFlags;
    const key = list.map((f) => f.c.id).join(',');
    const box = $('#flags');
    const z = map.zonMeta();
    if (key !== flagKey) {
      flagKey = key;
      box.innerHTML = '';
      flagEls = list.map((f) => {
        const c = f.c;
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'zflag';
        const col = (k) => (z && (z.accent[k] || z.palette[k])) || '#999';
        const lab = (k) => (z && z.labels[k]) || k;
        b.style.setProperty('--fc', col(c.to));
        b.innerHTML = `<span class="pole"></span><span class="pen"><span class="sw" style="background:${esc(col(c.from))}"></span>${esc(lab(c.from))} → <span class="sw" style="background:${esc(col(c.to))}"></span>${esc(lab(c.to))} · ${haFmt(c.ha)} ha</span>`;
        const plans = (z && z.plans) || [];
        const tip = `${plans[0] || ''}: ${c.fromLu || lab(c.from)} → ${plans[1] || ''}: ${c.toLu || lab(c.to)}, ${haFmt(c.ha)} ha${c.district ? ', ' + c.district : ''}${c.override ? ' (adjusted by hand to match the known site)' : ''}`;
        b.setAttribute('aria-label', tip);
        b.addEventListener('click', (ev) => { ev.stopPropagation(); showTip(b, tip); });
        box.appendChild(b);
        return { el: b, f };
      });
    }
    const placed = flagEls.length ? panelRects().slice() : [];
    flagEls.forEach(({ el, f }, i) => {
      const g = list[i] || f;
      const sx = g.x * T.s + T.ox, sy = g.y * T.s + T.oy;
      if (!el._w) { const pr = el.querySelector('.pen'); el._w = pr ? pr.offsetWidth : 120; }
      const r = [sx, sy - 30, sx + el._w + 4, sy - 8];
      let vis = !(sx < -20 || sx > T.w + 20 || sy < -20 || sy > T.h + 20);
      if (vis && placed.some((q) => !(r[2] < q[0] || r[0] > q[2] || r[3] < q[1] || r[1] > q[3]))) vis = false;
      if (vis) placed.push(r);
      put(el, 'visibility', vis ? 'visible' : 'hidden');
      put(el, 'tabIndex', vis ? 0 : -1);
      if (!vis) return;
      putXY(el, sx, sy);
      put(el, 'opacity', String(g.a == null ? 1 : Math.round(g.a * 50) / 50));
    });
  }

  /* panel rectangles (flags and chevrons avoid them): measured when the layout changes, not every frame */
  let panelCache = null;
  function panelRects() {
    if (!panelCache) {
      panelCache = ['#menu', '#key', '#card', '#zoomctl'].map((q) => $(q)).filter((el) => el && el.offsetParent)
        .map((el) => { const r = el.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; });
    }
    return panelCache;
  }
  function invalidatePanels() { panelCache = null; }

  function showTip(anchor, text) {
    if (flagTip) flagTip.remove();
    const t = document.createElement('div');
    t.className = 'ftip';
    t.setAttribute('role', 'status');
    t.textContent = text;
    const r = anchor.getBoundingClientRect();
    t.style.left = Math.max(8, Math.min(window.innerWidth - 300, r.left)) + 'px';
    t.style.top = Math.max(8, r.top - 46) + 'px';
    $('#app').appendChild(t);
    flagTip = t;
  }

  function renderChevrons() {
    const box = $('#chev');
    box.innerHTML = '';
    if (!map || !map.lastT || yearData.Y !== S.Y) return;
    const T = map.lastT, band = map.band(), tg = map.layerToggles();
    const inset = 26;
    const L = 8, Rr = T.w - 8, Tt = 8, Bb = T.h - 8;
    const cx = (L + Rr) / 2, cy = (Tt + Bb) / 2;
    const groups = [];
    const reach = 3 * Math.hypot(T.w, T.h);
    yearData.list.forEach((c) => {
      if (!bandOK(c, band, tg)) return;
      const b = c.bbox;
      const x = ((b[0] + b[2]) / 2) * T.s + T.ox, y = ((b[1] + b[3]) / 2) * T.s + T.oy;
      if (x > L && x < Rr && y > Tt && y < Bb) return;
      // intersect the ray from the centre with the (inset) view rectangle
      const dx = x - cx, dy = y - cy;
      const kx = dx ? ((dx > 0 ? Rr - inset : L + inset) - cx) / dx : Infinity;
      const ky = dy ? ((dy > 0 ? Bb - inset : Tt + inset) - cy) / dy : Infinity;
      const k = Math.min(kx, ky);
      const ex = cx + dx * k, ey = cy + dy * k;
      if (Math.hypot(dx, dy) > reach) return;
      const sector = ((Math.round(Math.atan2(dy, dx) / (Math.PI / 4)) % 8) + 8) % 8;
      const g = groups.find((q) => q.sector === sector);
      const ix = (b[0] + b[2]) / 2, iy = (b[1] + b[3]) / 2;
      if (g) { g.n++; g.ix += ix; g.iy += iy; g.sx += ex; g.sy += ey; } else groups.push({ sector, n: 1, ix, iy, sx: ex, sy: ey });
    });
    groups.forEach((g) => {
      g.ex = g.sx / g.n; g.ey = g.sy / g.n;
      g.ang = Math.atan2(g.iy / g.n * T.s + T.oy - cy, g.ix / g.n * T.s + T.ox - cx);
    });
    // keep chevrons clear of the panels
    const avoid = ['#menu', '#key', '#card', '#zoomctl'].map((q) => $(q)).filter((el) => el && el.offsetParent)
      .map((el) => el.getBoundingClientRect());
    groups.forEach((g) => {
      for (const r of avoid) {
        if (g.ex > r.left - 20 && g.ex < r.right + 20 && g.ey > r.top - 16 && g.ey < r.bottom + 16) {
          const opts = [[r.left - 30, g.ey], [r.right + 30, g.ey], [g.ex, r.top - 22], [g.ex, r.bottom + 22]]
            .filter(([x, y]) => x > 20 && x < T.w - 20 && y > 20 && y < T.h - 20);
          opts.sort((a, b) => Math.hypot(a[0] - g.ex, a[1] - g.ey) - Math.hypot(b[0] - g.ex, b[1] - g.ey));
          if (opts.length) { g.ex = opts[0][0]; g.ey = opts[0][1]; }
        }
      }
    });
    groups.forEach((g) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'chev';
      b.style.left = g.ex + 'px';
      b.style.top = g.ey + 'px';
      const deg = (g.ang * 180) / Math.PI;
      b.innerHTML = `<span class="n">${g.n}</span><span class="ar" style="transform:rotate(${deg}deg)">➜</span>`;
      b.setAttribute('aria-label', `${g.n} change${g.n > 1 ? 's' : ''} this year outside the view: pan there`);
      b.title = `${g.n} change${g.n > 1 ? 's' : ''} this year outside the view`;
      b.addEventListener('click', () => map.panTo(g.ix / g.n, g.iy / g.n));
      box.appendChild(b);
    });
  }

  function onFrame(T) {
    placePins(T);
    placeFlags(T);
  }

  let lastBand = null;
  /* moveend: the lists, card, pins and ledger follow the view. Debounced and run when the browser is idle, so the end
     of a pan or zoom never hitches; each panel is only rewritten when its content changed. */
  let meTimer = null, meIdle = null;
  function onMoveEnd() {
    if (!map) return;
    invalidatePanels();
    clearTimeout(meTimer);
    if (meIdle && window.cancelIdleCallback) cancelIdleCallback(meIdle);
    meTimer = setTimeout(() => {
      meIdle = window.requestIdleCallback ? requestIdleCallback(moveEndWork, { timeout: 300 }) : (moveEndWork(), null);
    }, 120);
  }
  function setHTML(el, h) {
    if (el._h === h) return false;
    el._h = h;
    el.innerHTML = h;
    return true;
  }
  function moveEndWork() {
    meIdle = null;
    if (!map) return;
    const b = map.band();
    renderMenu();
    updateKeyHead();
    buildPins();
    if (S.mode === 'scrub') renderCardBody();
    computeStaticFlags();
    flagKey = '';
    renderChevrons();
    if (b !== lastBand) { lastBand = b; renderKey(); } else renderLedger();
  }

  /* ---------------------------------------------------------------- compare divider */
  let cmpX = 0.5;
  function updateCompareLabels() {
    const e = map.compareEra();
    $('#cmpL').textContent = e ? map.E[e].label : '';
    $('#cmpR').textContent = yearLabel(S.Y);
  }
  function syncCompare() {
    if (!S.compare) return;
    S.compare = !!map.compareEra() && S.Y !== VIEWS.years[0].y;
    if (!S.compare) map.setCompare(false);
    $('#compare').hidden = !S.compare;
    updateCompareLabels();
    $('#compareToggle').setAttribute('aria-pressed', String(S.compare));
  }
  function setCompare(on) {
    S.compare = on;
    map.setCompare(on, cmpX);
    S.compare = on && !!map.compareEra();
    $('#compare').hidden = !S.compare;
    $('#compare').style.left = cmpX * 100 + '%';
    updateCompareLabels();
    renderKey();
  }
  function moveCompare(fx) {
    cmpX = Math.max(0.03, Math.min(0.97, fx));
    $('#compare').style.left = cmpX * 100 + '%';
    map.setCompare(true, cmpX);
  }

  /* ---------------------------------------------------------------- wiring */
  function toast(msg) {
    const t = document.createElement('div');
    t.className = 'toast';
    t.setAttribute('role', 'status');
    t.textContent = msg;
    $('#app').appendChild(t);
    setTimeout(() => t.remove(), 1800);
  }

  function wire() {
    const setDrawer = (open) => { S.open = open; renderMenu(); invalidatePanels(); if (open && narrow()) setTimeout(() => $('#menuClose').focus(), 0); };
    $('#menuToggle').addEventListener('click', () => setDrawer(!S.open));
    $('#menuClose').addEventListener('click', () => { setDrawer(false); });
    $('#evBtn').addEventListener('click', () => setDrawer(!S.open));
    $('#cevents').addEventListener('click', (ev) => {
      const b = ev.target.closest('button');
      if (!b) return;
      if (b.dataset.drawer) setDrawer(true);
      else if (b.dataset.go != null) openStory(+b.dataset.go);
    });
    $('#dockMin').addEventListener('click', () => { S.min = !S.min; store.set('dockMin', S.min ? '1' : '0'); renderCard(); invalidatePanels(); });
    $('#menuBody').addEventListener('click', (ev) => {
      const b = ev.target.closest('button');
      if (!b) return;
      if (b.dataset.go != null) { if (narrow()) { S.open = false; renderMenu(); } openStory(+b.dataset.go); }
      else if (b.dataset.year) {
        const y = +b.dataset.year;
        if (y !== S.Y) jumpYear(y, y > S.Y ? 1 : -1);
      } else if (b.dataset.earlier) { S.earlier = !S.earlier; renderMenu(); }
      else if (b.dataset.filt) {
        S.filt = b.dataset.filt;
        renderMenu();
        buildPins();
        renderCardCtl();
        if (S.mode === 'scrub') renderCardBody();
      }
    });
    $('#prev').addEventListener('click', () => (S.mode === 'story' ? storyStep(-1) : stepYear(-1)));
    $('#next').addEventListener('click', () => (S.mode === 'story' ? storyStep(1) : stepYear(1)));
    $('#play').addEventListener('click', play);
    $('#back').addEventListener('click', backToView);
    $('#share').addEventListener('click', () => {
      setHash();
      const url = location.href;
      (navigator.clipboard ? navigator.clipboard.writeText(url) : Promise.reject()).then(() => toast('Link copied'), () => toast(url));
    });
    // scrubber: dragging is instant, release animates the last step
    const sc = $('#scrubber');
    // the label follows the thumb at once; the map and panels follow once the thumb rests (120 ms), so a fast drag
    // does not start tile downloads for every year it passes
    let dragDir = 1, dragging = false, dragRest = null;
    sc.addEventListener('input', () => {
      const y = VIEWS.years[+sc.value].y;
      dragDir = y >= S.Y ? 1 : -1;
      exitStory();
      stopPlay();
      dragging = true;
      seq++;
      map.finish();
      S.Y = S.shown = S.target = y;
      $('#ctitle').textContent = yearLabel(y);
      renderCardCtl();
      updateKeyHead();
      clearTimeout(dragRest);
      dragRest = setTimeout(() => {
        if (S.Y !== y || !dragging) return;
        if (map.Y !== y) map.setYear(y);
        renderAll();
      }, 120);
    });
    sc.addEventListener('change', () => {
      if (!dragging) return;
      dragging = false;
      clearTimeout(dragRest);
      const y = VIEWS.years[+sc.value].y;
      // already showing the year (the thumb rested): stay; otherwise animate into it from the year before
      if (map.Y === y) { S.Y = S.shown = S.target = y; renderAll(); setHash(); }
      else jumpYear(y, dragDir);
    });
    $('#centries').addEventListener('pointerover', (ev) => {
      const b = ev.target.closest('[data-entry]');
      if (b && b !== lastEntry) { lastEntry = b; const c = entryRefs[+b.dataset.entry]; if (c) map.replay(c); }
    });
    $('#centries').addEventListener('pointerout', (ev) => { if (!ev.relatedTarget || !ev.currentTarget.contains(ev.relatedTarget)) lastEntry = null; });
    $('#centries').addEventListener('focusin', (ev) => {
      const b = ev.target.closest('[data-entry]');
      if (b) { const c = entryRefs[+b.dataset.entry]; if (c) map.replay(c); }
    });
    $('#centries').addEventListener('click', (ev) => {
      const b = ev.target.closest('[data-entry]');
      if (b) { const c = entryRefs[+b.dataset.entry]; if (c) map.replay(c); }
    });
    // story outlines: fetch on the first sign of interest (pointer on a pin, the drawer opened) so the first story click
    // does not wait for the whole file
    const warmGeom = () => loadGeom();
    ['#pins', '#menu', '#evBtn', '#cevents'].forEach((q) => { const el = $(q); if (el) { el.addEventListener('pointerover', warmGeom, { once: true }); el.addEventListener('focusin', warmGeom, { once: true }); } });
    // pins, zoning flags and chevrons sit above the map: wheel and drags that start on them still move the map
    const vp = map.map.getViewport();
    ['#pins', '#flags', '#chev'].forEach((q) => {
      const box = $(q);
      if (!box) return;
      box.addEventListener('wheel', (e) => map.onWheel(e), { passive: false });
      box.addEventListener('pointerdown', (e) => {
        if (e.button > 0 || !e.target.closest('button, .zflag, a')) return;
        const x0 = e.clientX, y0 = e.clientY, init = e;
        const mv = (m) => {
          if (Math.hypot(m.clientX - x0, m.clientY - y0) < 6) return;
          done();
          box._dragged = true;
          vp.dispatchEvent(new PointerEvent('pointerdown', init));   // OL tracks the rest of the gesture on the document
          vp.dispatchEvent(new PointerEvent('pointermove', m));
        };
        const done = () => { window.removeEventListener('pointermove', mv); window.removeEventListener('pointerup', done); window.removeEventListener('pointercancel', done); };
        window.addEventListener('pointermove', mv);
        window.addEventListener('pointerup', done);
        window.addEventListener('pointercancel', done);
      });
      // a drag that started on a pin is a pan, not a click
      box.addEventListener('click', (e) => { if (box._dragged) { box._dragged = false; e.stopPropagation(); e.preventDefault(); } }, true);
      box.addEventListener('pointerdown', () => { box._dragged = false; }, true);
    });
    $('#zin').addEventListener('click', () => map.zoomBy(2));
    $('#zout').addEventListener('click', () => map.zoomBy(0.5));
    $('#zhome').addEventListener('click', () => map.home());
    $('#places').addEventListener('change', (ev) => {
      const p = VIEWS.presets.find((x) => x.id === ev.target.value);
      if (p) map.flyTo(map.presetTarget(p));
      ev.target.value = '';
    });
    $('#keyToggle').addEventListener('click', () => { S.keyOpen = !S.keyOpen; renderKey(); });
    $('#changesToggle').addEventListener('click', async () => {
      S.changes = !S.changes;
      if (S.changes) S.keyOpen = true;
      await map.setShowChanges(S.changes);
      computeStaticFlags();
      flagKey = '';
      renderKey();
    });
    document.querySelectorAll('.tg').forEach((b) => b.addEventListener('click', () => {
      const tg = Object.assign({}, map.layerToggles());
      tg[b.dataset.tg] = !tg[b.dataset.tg];
      map.toggles = tg;
      map.map.render();
      renderKey();
      renderChevrons();
      renderCardBody();
      computeStaticFlags();
      flagKey = '';
    }));
    $('#tgReset').addEventListener('click', () => { map.toggles = null; map.map.render(); renderKey(); renderChevrons(); renderCardBody(); computeStaticFlags(); flagKey = ''; });
    $('#ledger').addEventListener('pointerover', (ev) => {
      const b = ev.target.closest('.led');
      map.setLedgerHover(b ? { from: b.dataset.from, to: b.dataset.to } : null);
    });
    $('#ledger').addEventListener('pointerleave', () => map.setLedgerHover(null));
    $('#ledger').addEventListener('focusin', (ev) => {
      const b = ev.target.closest('.led');
      if (b) map.setLedgerHover({ from: b.dataset.from, to: b.dataset.to });
    });
    $('#ledger').addEventListener('focusout', () => map.setLedgerHover(null));
    $('#compareToggle').addEventListener('click', () => setCompare(!S.compare));
    const h = $('.cmp-handle');
    h.addEventListener('pointerdown', (ev) => {
      h.setPointerCapture(ev.pointerId);
      const mv = (e2) => moveCompare(e2.clientX / window.innerWidth);
      const up = () => { h.removeEventListener('pointermove', mv); h.removeEventListener('pointerup', up); h.removeEventListener('lostpointercapture', up); };
      h.addEventListener('pointermove', mv);
      h.addEventListener('pointerup', up);
      h.addEventListener('lostpointercapture', up);
    });
    h.addEventListener('keydown', (ev) => {
      if (ev.key === 'ArrowLeft' || ev.key === 'ArrowRight') {
        ev.preventDefault();
        ev.stopPropagation();
        moveCompare(cmpX + (ev.key === 'ArrowLeft' ? -0.04 : 0.04));
      }
    });
    document.addEventListener('click', (ev) => { if (flagTip && !ev.target.closest('.zflag')) { flagTip.remove(); flagTip = null; } });
    window.addEventListener('hashchange', () => {
      const hh = parseHash();
      if (hh.event != null && hh.event !== S.k) openStory(hh.event, { fromHash: true });
      else if (hh.event == null && S.mode === 'story') {
        const v = S.returnView;
        exitStory();
        if (hh.year != null && hh.year !== S.Y) jumpYear(hh.year, hh.year > S.Y ? 1 : -1); else setHash();
        if (v) map.flyTo(v, 1100);           // Back from a story: return to the reader's view
      } else if (hh.event == null && hh.year != null && hh.year !== S.Y) jumpYear(hh.year, hh.year > S.Y ? 1 : -1);
    });
    document.addEventListener('keydown', (ev) => {
      const t = ev.target, tag = (t.tagName || '').toLowerCase();
      if (tag === 'select' || tag === 'textarea' || ev.metaKey || ev.ctrlKey || ev.altKey) return;
      if (tag === 'input' && t.type !== 'range') return;
      if (tag === 'input' && (ev.key === 'ArrowLeft' || ev.key === 'ArrowRight' || ev.key === 'Home' || ev.key === 'End')) return;
      if (ev.key === 'ArrowRight') { ev.preventDefault(); S.mode === 'story' ? storyStep(1) : stepYear(1); }
      else if (ev.key === 'ArrowLeft') { ev.preventDefault(); S.mode === 'story' ? storyStep(-1) : stepYear(-1); }
      else if (ev.key === ' ' || ev.key === 'Spacebar') {
        if (tag === 'button' || tag === 'a') return;
        if (ev.repeat) { ev.preventDefault(); return; }
        ev.preventDefault();
        play();
      } else if (ev.key === '+' || ev.key === '=') map.zoomBy(2);
      else if (ev.key === '-' || ev.key === '_') map.zoomBy(0.5);
      else if (ev.key === '0') map.home();
      else if (ev.key === 'Escape') {
        // close the topmost thing; leaving a story by Escape also takes the camera back to the reader's view
        if (flagTip) { flagTip.remove(); flagTip = null; }
        else if (S.open) { S.open = false; renderMenu(); invalidatePanels(); const mt = $('#menuToggle'); if (mt) mt.focus(); }
        else if (S.keyOpen) { S.keyOpen = false; renderKey(); }
        else if (S.mode === 'story') backToView();
        else map.finish();
      }
    });
    let rz = null;
    window.addEventListener('resize', () => {
      clearTimeout(rz);
      rz = setTimeout(() => { renderMenu(); renderChevrons(); if (map.lastT) onFrame(map.lastT); }, 150);
    });
  }
  let lastEntry = null;

  boot().catch((err) => {
    console.error(err);
    const d = document.createElement('p');
    d.className = 'noscript';
    d.textContent = 'The map could not load. Please reload the page.';
    $('#app').appendChild(d);
  });
})();
