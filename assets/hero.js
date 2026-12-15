/* Home hero: the car is drawn, comes to life, flies apart into an exploded view and goes back together.
   One part at a time turns red with its name (design rule: one red item per frame). Hover or tap a part
   to pick it; click to open its page. */
(() => {
  const svg = document.getElementById('hero-car');
  if (!svg) return;
  const parts = [...svg.querySelectorAll('.hp')];
  // chapters whose video is not out yet: name says when, no link
  try {
    const { pages } = JSON.parse(document.getElementById('catalog-data').textContent);
    const day = new Intl.DateTimeFormat(undefined, { month: 'short', day: 'numeric' });
    pages.forEach(pg => {
      const t = pg.date ? Date.parse(pg.date + ':00+06:00') : 0;
      if (t <= Date.now()) return;
      parts.filter(p => (p.dataset.href || '').replace(/\/$/, '') === pg.slug).forEach(p => {
        p.dataset.soon = '1'; p.dataset.name += ` · coming ${day.format(t)}`;
      });
    });
  } catch (e) { /* no catalog on this page */ }
  const linked = parts.filter(p => p.dataset.href);
  const tag = svg.getElementById ? svg.getElementById('hero-tag') : svg.querySelector('#hero-tag');
  const tagLine = tag.querySelector('.leader'), tagDot = tag.querySelector('.leader-dot');
  const tagBox = tag.querySelector('.tag-box'), tagRect = tagBox.querySelector('rect'), tagText = tagBox.querySelector('text');
  const btn = document.getElementById('hero-toggle');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // part data: offset, a stagger delay and its resting box (for the label)
  const meta = new Map();
  parts.forEach((p, i) => {
    const b = p.getBBox();
    meta.set(p, { dx: +p.dataset.x, dy: +p.dataset.y, rot: +p.dataset.r || 0, delay: (i % 9) * 0.035,
                  cx: b.x + b.width / 2, cy: b.y + b.height / 2, top: b.y, bottom: b.y + b.height, w: b.width,
                  dir: p.dataset.tag || 'up' });
  });
  const wheels = [...svg.querySelectorAll('.spin')];

  const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  const clamp = t => Math.max(0, Math.min(1, t));

  let E = 0;            // explode amount 0..1 (before stagger)
  let roll = 0;         // wheel angle from driving
  function apply() {
    parts.forEach(p => {
      const m = meta.get(p);
      const e = ease(clamp((E - m.delay) / (1 - 0.3)));
      m.e = e;
      p.setAttribute('transform', `translate(${(m.dx * e).toFixed(2)} ${(m.dy * e).toFixed(2)}) rotate(${(m.rot * e).toFixed(2)} ${m.cx} ${m.cy})`);
    });
    wheels.forEach(w => {
      const hp = w.closest('.hp'), m = meta.get(hp);
      const a = roll + (m.dx * m.e) / 66 * 57.3;          // a wheel that slides out also rolls
      w.setAttribute('transform', `rotate(${a.toFixed(1)} ${w.dataset.cx} ${w.dataset.cy})`);
    });
    if (active) placeTag(active);
  }

  // ---- the red part + its label ----
  let active = null;
  function setActive(p) {
    if (active === p) return;
    if (active) active.classList.remove('on');
    active = p;
    if (!p) { tag.classList.remove('show'); return; }
    p.classList.add('on');
    tagText.textContent = p.dataset.name + (p.dataset.href && !p.dataset.soon ? '  →' : '');
    const w = tagText.getComputedTextLength() + 28;
    tagRect.setAttribute('width', w); tagRect.setAttribute('x', -w / 2); tagText.setAttribute('x', 0);
    tag.classList.add('show');
    placeTag(p);
  }
  function placeTag(p) {
    const m = meta.get(p), e = m.e || 0;
    const x = m.cx + m.dx * e;
    let y, ty;                                     // y: where the leader touches the part; ty: label centre
    if (m.dir === 'down') { y = m.bottom + m.dy * e - 4; ty = Math.min(536, y + 44); }
    else if (m.dir === 'in') { y = m.top + m.dy * e + 120; ty = y - 52; }
    else { y = m.top + m.dy * e + 4; ty = Math.max(26, y - 46); }
    tagBox.setAttribute('transform', `translate(${x} ${ty - 15})`);
    const edge = ty + (ty < y ? 15 : -15);
    tagLine.setAttribute('x1', x); tagLine.setAttribute('y1', edge);
    tagLine.setAttribute('x2', x); tagLine.setAttribute('y2', y);
    tagDot.setAttribute('cx', x); tagDot.setAttribute('cy', y);
  }

  // ---- timeline ----
  const T = { hold: 2.6, apart: 1.9, show: 6.4, together: 1.9 };
  const LOOP = T.hold + T.apart + T.show + T.together;
  let t0 = null, mode = 'auto', target = 0, last = 0, pick = 0, hovering = null, byHover = false, back = null;

  function frame(now) {
    const dt = last ? Math.min(.05, (now - last) / 1000) : 0; last = now;
    if (mode === 'auto') {
      if (t0 === null) t0 = now;
      const t = ((now - t0) / 1000) % LOOP;
      let e;
      if (t < T.hold) e = 0;
      else if (t < T.hold + T.apart) e = (t - T.hold) / T.apart;
      else if (t < T.hold + T.apart + T.show) e = 1;
      else e = 1 - (t - T.hold - T.apart - T.show) / T.together;
      E = e;
      // drive while assembled: wheels turn and the road streaks slide
      svg.classList.toggle('driving', t < T.hold);
      if (t < T.hold) roll += dt * 360;
      // during the exploded hold, show four parts, each in turn
      const s = t - T.hold - T.apart;
      if (s > 0.2 && s < T.show - 0.2 && !hovering) {
        const slot = Math.floor((s - 0.2) / ((T.show - 0.4) / 4));
        setActive(linked[(pick + slot) % linked.length]);
      } else if (!hovering) {
        if (active && s >= T.show - 0.2) pick = (pick + 4) % linked.length;
        setActive(null);
      }
    } else {
      E += Math.sign(target - E) * Math.min(Math.abs(target - E), dt / 1.4);
      svg.classList.remove('driving');
    }
    apply();
    syncBtn();
    requestAnimationFrame(frame);
  }

  function manual(to) {
    mode = 'manual'; target = to;
    if (!to) setActive(null);
  }
  // the button always says what it will do next: apart -> "Put it together", together -> "Take it apart"
  const isApart = () => mode === 'manual' ? target === 1 : E > 0.5;
  function syncBtn() {
    if (!btn) return;
    const label = isApart() ? 'Put it together' : 'Take it apart';
    if (btn.textContent !== label) { btn.textContent = label; btn.setAttribute('aria-pressed', isApart() ? 'true' : 'false'); }
  }
  btn && btn.addEventListener('click', () => { byHover = false; clearTimeout(back); manual(isApart() ? 0 : 1); syncBtn(); });
  // after a hover, go back to the loop (only if the button didn't take over)
  svg.addEventListener('pointerleave', () => {
    if (!byHover) return;
    back = setTimeout(() => { byHover = false; setActive(null); mode = 'auto'; t0 = performance.now() - (T.hold + T.apart + T.show) * 1000; }, 1400);
  });

  // hover / focus / click on parts
  linked.forEach(p => {
    const enter = () => {
      clearTimeout(back); hovering = p;
      if (mode === 'auto') { byHover = true; manual(1); }
      setActive(p);
    };
    p.addEventListener('pointerenter', enter);
    p.addEventListener('focus', enter);
    p.addEventListener('pointerleave', () => { hovering = null; });
    p.addEventListener('click', () => { if (E > .5) { if (!p.dataset.soon) location.href = p.dataset.href; } else manual(1); });
    p.addEventListener('keydown', e => { if (e.key === 'Enter' && !p.dataset.soon) location.href = p.dataset.href; });
  });
  svg.addEventListener('click', e => { if (!e.target.closest('.hp[data-href]') && E < .5) manual(1); });

  if (reduce) { manual(1); E = 1; apply(); setActive(linked.find(p => p.id === 'p-engine')); requestAnimationFrame(frame); return; }

  // first view: draw the lines like a pen, then fill (the schematic comes to life), then start the loop
  svg.querySelectorAll('path, circle, rect, line, ellipse, polyline').forEach(el => el.setAttribute('pathLength', '1'));
  svg.classList.add('drawing');
  apply();
  setTimeout(() => { svg.classList.remove('drawing'); svg.classList.add('alive'); requestAnimationFrame(frame); }, 1900);
})();
