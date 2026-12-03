/* Singapore, Moving Day: UI (history menu, key, event card, pins, keyboard, deep links) around LandMap. */
(function () {
  'use strict';
  const $ = (s) => document.querySelector(s);
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  const INK = '#1E2B3C', PLAN = '#5F86AE';
  const RM = window.matchMedia('(prefers-reduced-motion: reduce)');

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
  const LEGEND = [['Homes', '#F7D58B'], ['Offices & shops', '#9CC3EE'], ['Industry', '#C9B3E6'], ['Port & airport', '#C3CBD6'],
    ['Schools & civic', '#F3A9B4'], ['Defence', '#B9BF92'], ['Reserve (undecided)', '#FBFAF5', 'hatch'], ['Parks & nature', '#9AD07A'],
    ['Sports & golf', '#BEDD7A'], ['Water', '#5DB5DA'], ['Planned land / white model = plan', '#EAF5FB', 'plan']];
  const CHG_LEGEND = '<span class="key-sep"></span>' +
    '<span class="lg chg"><span class="sw" style="background:repeating-linear-gradient(45deg,rgba(244,205,130,.6) 0 2px,#A9741F 2px 3.5px);border-color:#A9741F"></span>Land added</span>' +
    '<span class="lg chg"><span class="sw" style="background:#fff;border:2px solid #0E9C8F"></span>New landmark</span>' +
    '<span class="lg chg"><span class="sw" style="background:#fff;border:2px dashed #D64545"></span>Demolished / gone</span>' +
    '<span class="lg chg"><span class="sw" style="background:#fff;border:2px dotted #9D7BD0"></span>Zoning changed (new class colour)</span>';

  const bucket = (y) => (y <= 2027 ? String(y) : y <= 2030 ? '2028–30' : y < 2040 ? '2030s' : '2040s–50s');
  const narrow = () => window.innerWidth < 720;

  const S = { k: 0, filt: 'all', open: !narrow(), playing: false, changes: false, compare: false, keyOpen: false };
  let ALL = [], L = [], VIEWS = null, map = null, ERA = {}, timer = null, lastFocus = null;

  async function boot() {
    const [events, views, manifest] = await Promise.all(['data/events.json', 'data/views.json', 'tiles/manifest.json']
      .map((u) => fetch(u).then((r) => { if (!r.ok) throw new Error(u); return r.json(); })));
    VIEWS = views;
    views.eras.forEach((e) => (ERA[e.id] = e));
    ALL = events.map((e, k) => Object.assign(e, { k, b: bucket(e.y) }));
    map = new window.LandMap({
      target: 'map', fxCanvas: $('#fx'), manifest, tilesBase: 'tiles/', changesBase: 'data/changes/',
      minResolution: manifest.min_resolution || 0.5, padding
    });
    window.__sgmap = map;   // handy for debugging in the console
    await map.loadEventHl();
    map.onFrame(placePins);
    map.map.on('moveend', updateKeyHead);
    views.presets.forEach((p) => {
      const o = document.createElement('option');
      o.value = p.id; o.textContent = p.label;
      $('#places').appendChild(o);
    });
    wire();
    const fromHash = idFromHash();
    const start = fromHash != null ? fromHash : 0;
    applyFilter();
    if (fromHash == null) {
      // first visit: the whole island, then the first change
      map.showEraNow(ALL[start].era);
      map.flyTo(map.homeTarget(), 0);
    }
    go(start, { instant: true, noHash: fromHash == null });
    new ResizeObserver(() => {
      document.documentElement.style.setProperty('--card-h', $('#card').offsetHeight + 'px');
    }).observe($('#card'));
  }

  function idFromHash() {
    const m = /(?:^|[#&])event=([^&]+)/.exec(location.hash);
    if (!m) return null;
    const id = decodeURIComponent(m[1]);
    const e = ALL.find((x) => x.id === id);
    return e ? e.k : null;
  }

  function padding() {
    const n = narrow();
    const menu = $('#menu'), key = $('#key'), card = $('#card');
    if (n) {
      const top = Math.max(menu.getBoundingClientRect().bottom, key.offsetParent ? key.getBoundingClientRect().bottom : 0);
      return { l: 0, r: 0, t: top + 40, b: card.offsetHeight + 30 };
    }
    return { l: S.open ? menu.offsetWidth + 24 : 0, r: 0, t: 70, b: 40 };
  }

  function applyFilter() {
    L = S.filt === 'all' ? ALL : ALL.filter((e) => (CAT[e.c] || {}).g === S.filt);
  }

  function cur() { return ALL[S.k]; }
  function posOf(k) { return L.findIndex((e) => e.k === k); }

  /* ---------------------------------------------------------------- navigation */
  function go(k, opts) {
    opts = opts || {};
    if (!opts.fromPlay) stopPlay();
    const prevEra = map.era;
    S.k = k;
    const e = cur();
    if (!opts.noHash) history.replaceState(null, '', '#event=' + encodeURIComponent(e.id));
    render();
    const anim = $('#card');
    anim.classList.remove('anim'); void anim.offsetWidth; anim.classList.add('anim');
    const cmp = S.compare;
    if (cmp) map.setCompare(false);
    const p = map.showEvent(e, { instant: opts.instant });
    return p.then(() => {
      if (cmp && S.compare && S.k === k) map.setCompare(true, cmpX);
      if (prevEra !== map.era) updateCompareLabels();
      if (S.k === k) renderKey();
    });
  }

  function goPos(q) {
    const e = L[Math.max(0, Math.min(L.length - 1, q))];
    if (e) go(e.k);
  }

  function stopPlay() {
    if (timer) clearTimeout(timer);
    timer = null;
    if (S.playing) { S.playing = false; renderCard(); }
  }

  function play() {
    if (S.playing) { stopPlay(); return; }
    let pos = posOf(S.k);
    if (pos >= L.length - 1) pos = 0;
    S.playing = true;
    renderCard();
    const step = (k) => {
      const t0 = performance.now();
      go(k, { fromPlay: true }).then(() => {
        if (!S.playing) return;
        const wait = Math.max(RM.matches ? 3500 : 1800, 4200 - (performance.now() - t0));
        timer = setTimeout(() => {
          if (!S.playing) return;
          const q = posOf(S.k);
          if (q < 0 || q >= L.length - 1) { stopPlay(); return; }
          step(L[q + 1].k);
        }, wait);
      });
    };
    step(L[pos].k);
  }

  /* ---------------------------------------------------------------- render */
  function render() { renderMenu(); renderKey(); renderCard(); buildPins(); }

  function renderMenu() {
    const e = cur(), pos = posOf(e.k), N = L.length;
    const menu = $('#menu');
    menu.classList.toggle('closed', !S.open);
    $('#menuToggle').setAttribute('aria-expanded', String(S.open));
    $('#menuYear').textContent = e.b;
    $('#menuCount').textContent = `${pos + 1} / ${N}`;
    if (!S.open) { $('#menuBody').innerHTML = ''; return; }
    const af = document.activeElement && document.activeElement.dataset ? document.activeElement.dataset.fid : null;
    const BUCKETS = [];
    ALL.forEach((x) => { if (!BUCKETS.includes(x.b)) BUCKETS.push(x.b); });
    const counts = {};
    L.forEach((x) => (counts[x.b] = (counts[x.b] || 0) + 1));
    let h = '<div class="filters" role="group" aria-label="Filter by kind">';
    FILT.forEach(([k, name, ic]) => {
      h += `<button type="button" class="filt" data-fid="f-${k}" data-filt="${k}" aria-pressed="${k === S.filt}">${ic} ${esc(name)}</button>`;
    });
    h += '</div><div class="years" role="group" aria-label="Year">';
    BUCKETS.forEach((b) => {
      const sel = b === e.b, n = counts[b] || 0, fut = !/^\d{4}$/.test(b) || +b > 2026;
      const name = /^\d{4}$/.test(b) ? "'" + b.slice(2) : b.replace('2040s–50s', "'40s–50s").replace('2028–30', "'28–30").replace('2030s', "'30s");
      h += `<button type="button" class="yb${b.length > 4 ? ' wide' : ''}${fut ? ' fut' : ''}${n ? '' : ' empty'}" data-fid="y-${esc(b)}" data-bucket="${esc(b)}" aria-pressed="${sel}" aria-label="${esc(b)}: ${n} changes"${n ? '' : ' aria-disabled="true"'}>${esc(name)}</button>`;
    });
    h += '</div>';
    const inYear = L.filter((x) => x.b === e.b);
    const cy = inYear.findIndex((x) => x.k === e.k);
    const WIN = narrow() ? 5 : 9;
    const s0 = Math.max(0, Math.min(inYear.length - WIN, cy - Math.floor(WIN / 2)));
    const shown = inYear.slice(s0, s0 + WIN);
    h += '<ol class="rows">';
    if (s0 > 0) h += `<li><button type="button" class="more" data-fid="above" data-go="${inYear[s0 - 1].k}">▲ ${s0} earlier this year</button></li>`;
    shown.forEach((x) => {
      const c = CAT[x.c] || CAT.landmark_open, sel = x.k === e.k;
      h += `<li><button type="button" class="row" data-fid="r-${x.k}" data-go="${x.k}" aria-current="${sel}">` +
        `<span class="ic${x.f ? ' plan' : ''}" style="--c:${c.col}" aria-hidden="true">${c.ic}</span>` +
        `<span class="tx"><span class="t">${esc(x.t)}</span><span class="sub">${esc(x.d || x.yl)}${x.p ? ' · ' + esc(x.p) : ''}</span></span></button></li>`;
    });
    const below = inYear.length - s0 - WIN;
    if (below > 0) h += `<li><button type="button" class="more" data-fid="below" data-go="${inYear[s0 + WIN].k}">▼ ${below} later this year</button></li>`;
    h += '</ol>';
    $('#menuBody').innerHTML = h;
    if (af) {
      const el = $('#menuBody').querySelector(`[data-fid="${CSS.escape(af)}"]`);
      if (el) el.focus({ preventScroll: true });
    }
  }

  function eraLabel(era) {
    const e = ERA[era];
    return era === 'far' ? '2040s–50s plans' : era === '2030' ? '2030 plans' : e ? e.label : era;
  }

  function placeLabel() {
    if (!map || !map.view.getCenter()) return 'Whole island';
    const r = map.view.getResolution();
    if (r > map.homeRes() * 0.55) return 'Whole island';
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
    const era = map.era || cur().era;
    const e = ERA[era];
    $('#keyHead').textContent = `${placeLabel()} · ${eraLabel(era)} · ${e ? e.master_plan : ''} zoning`;
  }

  function renderKey() {
    updateKeyHead();
    let h = LEGEND.map(([n, c, t]) => `<span class="lg"><span class="sw${t ? ' ' + t : ''}" style="background:${t === 'hatch' ? '' : c}"></span>${esc(n)}</span>`).join('');
    if (S.changes) h += CHG_LEGEND;
    $('#keyBody').innerHTML = h;
    $('#key').classList.toggle('open', S.keyOpen);
    $('#keyToggle').setAttribute('aria-expanded', String(S.keyOpen));
    const era = cur().era, first = era === VIEWS.eras[0].id;
    const ch = $('#changesToggle');
    ch.setAttribute('aria-pressed', String(S.changes));
    ch.disabled = first;
    ch.title = first ? '2003 is the first edition: nothing earlier to compare with' : `What changed since ${prevEra(era) ? eraLabel(prevEra(era)) : ''}`;
    const cp = $('#compareToggle');
    cp.setAttribute('aria-pressed', String(S.compare));
    cp.disabled = first;
  }

  function prevEra(era) {
    const i = VIEWS.eras.findIndex((e) => e.id === era);
    return i > 0 ? VIEWS.eras[i - 1].id : null;
  }

  function fmtDate(e) {
    const d = e.d;
    if (d && d.length > 4) {
      const dt = new Date(d + (d.length === 7 ? '-01' : ''));
      if (!isNaN(dt)) return dt.toLocaleDateString('en-GB', d.length === 7 ? { month: 'long', year: 'numeric', timeZone: 'UTC' } : { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });
    }
    return e.yl || '';
  }

  function renderCard() {
    const e = cur(), cm = CAT[e.c] || CAT.landmark_open, pos = posOf(e.k), N = L.length;
    const st = $('#stamp');
    st.textContent = cm.name;
    st.style.background = e.f ? PLAN : cm.col;
    $('#cdate').textContent = fmtDate(e) + (e.f ? ' · plan' : '');
    $('#ctitle').textContent = e.t;
    $('#cline').textContent = e.s;
    let meta = `📍 ${esc(e.p || 'Singapore')} · map: ${esc(eraLabel(e.era))}`;
    if (e.src && /^https?:\/\//.test(e.src)) meta += ` · <a href="${esc(e.src)}" target="_blank" rel="noopener noreferrer">source</a>`;
    $('#cmeta').innerHTML = meta;
    $('#prev').disabled = pos <= 0;
    $('#next').disabled = pos >= N - 1;
    $('#play').setAttribute('aria-label', S.playing ? 'Pause' : 'Play through the changes');
    $('#icPlay').hidden = S.playing;
    $('#icPause').hidden = !S.playing;
    $('#pos').textContent = `${pos + 1} of ${N}`;
    document.title = `${e.t} · Singapore, Moving Day`;
  }

  /* ---------------------------------------------------------------- pins */
  let pinEls = [];
  function buildPins() {
    const box = $('#pins');
    box.innerHTML = '';
    pinEls = [];
    const e = cur();
    const same = L.filter((x) => x.era === e.era && x.b === e.b && x.lon != null && x.k !== e.k).slice(0, 40);
    same.forEach((x) => {
      const c = CAT[x.c] || CAT.landmark_open;
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'pin pin-dot' + (x.f ? ' plan' : '');
      b.setAttribute('aria-label', `${x.d || x.yl}: ${x.t}`);
      b.title = `${x.d || x.yl}: ${x.t}`;
      b.innerHTML = `<span style="background:${c.col}"></span>`;
      b.addEventListener('click', () => go(x.k));
      box.appendChild(b);
      pinEls.push({ el: b, e: x, small: true });
    });
    if (e.lon != null) {
      const cm = CAT[e.c] || CAT.landmark_open;
      const d = document.createElement('div');
      d.className = 'pin pin-cur' + (e.f ? ' plan' : '');
      d.style.setProperty('--c', cm.col);
      d.setAttribute('aria-hidden', 'true');
      d.innerHTML = `<span class="ping"></span><span class="float"><span class="bubble">${cm.ic}</span><span class="label">${esc(e.p || e.t)}</span></span><span class="stem"></span><span class="foot"></span>`;
      box.appendChild(d);
      pinEls.push({ el: d, e, small: false });
    }
    if (map && map.lastT) placePins(map.lastT);
  }

  function placePins(T) {
    if (!pinEls.length) return;
    const placed = [];
    const big = pinEls.find((p) => !p.small);
    let bx = null;
    if (big) {
      const [x, y] = map.pinAnchor(big.e);
      const sx = x * T.s + T.ox, sy = y * T.s + T.oy;
      bx = [sx, sy];
      const h = big.el.offsetHeight || 70, w = big.el.offsetWidth || 42;
      big.el.style.transform = `translate(${sx - w / 2}px, ${sy - h}px)`;
      big.el.classList.toggle('flip', sx > T.w * 0.62);
      big.el.style.visibility = sx < -50 || sx > T.w + 50 || sy < -80 || sy > T.h + 80 ? 'hidden' : 'visible';
    }
    pinEls.forEach((p) => {
      if (!p.small) return;
      const [x, y] = map.px(p.e.lon, p.e.lat, p.e.era);
      const sx = x * T.s + T.ox, sy = y * T.s + T.oy;
      let show = sx > 0 && sx < T.w && sy > 0 && sy < T.h;
      if (show && bx && Math.hypot(sx - bx[0], sy - bx[1]) < 26) show = false;
      if (show && placed.some((q) => Math.hypot(q[0] - sx, q[1] - sy) < 15)) show = false;
      if (show) placed.push([sx, sy]);
      p.el.style.transform = `translate(${sx}px, ${sy}px)`;
      p.el.style.visibility = show ? 'visible' : 'hidden';
      p.el.tabIndex = show ? 0 : -1;
    });
  }

  /* ---------------------------------------------------------------- compare divider */
  let cmpX = 0.5;
  function updateCompareLabels() {
    const era = map.era, pe = prevEra(era);
    $('#cmpL').textContent = pe ? eraLabel(pe) : '';
    $('#cmpR').textContent = eraLabel(era);
  }
  function setCompare(on) {
    S.compare = on && !!prevEra(map.era);
    $('#compare').hidden = !S.compare;
    $('#compare').style.left = cmpX * 100 + '%';
    updateCompareLabels();
    map.setCompare(S.compare, cmpX);
    renderKey();
  }
  function moveCompare(fx) {
    cmpX = Math.max(0.03, Math.min(0.97, fx));
    $('#compare').style.left = cmpX * 100 + '%';
    map.setCompare(true, cmpX);
  }

  /* ---------------------------------------------------------------- events */
  function toast(msg) {
    const t = document.createElement('div');
    t.className = 'toast';
    t.setAttribute('role', 'status');
    t.textContent = msg;
    $('#app').appendChild(t);
    setTimeout(() => t.remove(), 1800);
  }

  function wire() {
    $('#menuToggle').addEventListener('click', () => { S.open = !S.open; renderMenu(); });
    $('#menuBody').addEventListener('click', (ev) => {
      const b = ev.target.closest('button');
      if (!b) return;
      if (b.dataset.go != null) go(+b.dataset.go);
      else if (b.dataset.bucket) {
        const first = L.find((x) => x.b === b.dataset.bucket);
        if (first) go(first.k);
      } else if (b.dataset.filt) {
        stopPlay();
        const k = b.dataset.filt, e = cur();
        const keep = k === 'all' || (CAT[e.c] || {}).g === k;
        S.filt = k;
        applyFilter();
        const nxt = keep ? e : (L.find((x) => x.y >= e.y) || L[L.length - 1]);
        if (nxt && nxt.k !== e.k) go(nxt.k); else render();
      }
    });
    $('#prev').addEventListener('click', () => goPos(posOf(S.k) - 1));
    $('#next').addEventListener('click', () => goPos(posOf(S.k) + 1));
    $('#play').addEventListener('click', play);
    $('#share').addEventListener('click', () => {
      const url = location.href.split('#')[0] + '#event=' + encodeURIComponent(cur().id);
      (navigator.clipboard ? navigator.clipboard.writeText(url) : Promise.reject()).then(() => toast('Link copied'), () => toast(url));
    });
    $('#zin').addEventListener('click', () => map.zoomBy(2));
    $('#zout').addEventListener('click', () => map.zoomBy(0.5));
    $('#zhome').addEventListener('click', () => map.home());
    $('#places').addEventListener('change', (ev) => {
      const p = VIEWS.presets.find((x) => x.id === ev.target.value);
      if (p) { map.skip(); map.flyTo(map.presetTarget(p)); }
      ev.target.value = '';
    });
    $('#keyToggle').addEventListener('click', () => { S.keyOpen = !S.keyOpen; renderKey(); });
    $('#changesToggle').addEventListener('click', () => {
      S.changes = !S.changes;
      if (S.changes) S.keyOpen = true;
      map.setShowChanges(S.changes);
      renderKey();
    });
    $('#compareToggle').addEventListener('click', () => setCompare(!S.compare));
    const h = $('.cmp-handle');
    h.addEventListener('pointerdown', (ev) => {
      h.setPointerCapture(ev.pointerId);
      const mv = (e2) => moveCompare(e2.clientX / window.innerWidth);
      const up = () => { h.removeEventListener('pointermove', mv); h.removeEventListener('pointerup', up); };
      h.addEventListener('pointermove', mv);
      h.addEventListener('pointerup', up);
    });
    h.addEventListener('keydown', (ev) => {
      if (ev.key === 'ArrowLeft' || ev.key === 'ArrowRight') {
        ev.preventDefault();
        ev.stopPropagation();
        moveCompare(cmpX + (ev.key === 'ArrowLeft' ? -0.04 : 0.04));
      }
    });
    window.addEventListener('hashchange', () => {
      const k = idFromHash();
      if (k != null && k !== S.k) {
        if (posOf(k) < 0) { S.filt = 'all'; applyFilter(); }
        go(k);
      }
    });
    document.addEventListener('keydown', (ev) => {
      const t = ev.target, tag = (t.tagName || '').toLowerCase();
      if (tag === 'input' || tag === 'select' || tag === 'textarea' || ev.metaKey || ev.ctrlKey || ev.altKey) return;
      if (ev.key === 'ArrowRight') { ev.preventDefault(); goPos(posOf(S.k) + 1); }
      else if (ev.key === 'ArrowLeft') { ev.preventDefault(); goPos(posOf(S.k) - 1); }
      else if (ev.key === ' ' || ev.key === 'Spacebar') {
        if (tag === 'button' || tag === 'a') return;
        ev.preventDefault();
        play();
      } else if (ev.key === '+' || ev.key === '=') map.zoomBy(2);
      else if (ev.key === '-' || ev.key === '_') map.zoomBy(0.5);
      else if (ev.key === '0') map.home();
      else if (ev.key === 'Escape') map.skip();
    });
    let rz = null;
    window.addEventListener('resize', () => {
      clearTimeout(rz);
      rz = setTimeout(() => { renderMenu(); if (map.lastT) placePins(map.lastT); }, 150);
    });
  }

  boot().catch((err) => {
    console.error(err);
    const d = document.createElement('p');
    d.className = 'noscript';
    d.textContent = 'The map could not load. Please reload the page.';
    $('#app').appendChild(d);
  });
})();
