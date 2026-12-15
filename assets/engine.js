/* Schematic Alive, Equation Alive, Matter Alive — "build it, run it, watch it" engine (shared kit).
   One engine for every episode. An episode page supplies:
     svg      the drawing (context lines + one <g> per draggable part, drawn at its slot position)
     parts    [{ id, slot, start:[x,y], hint }]   id = <g id> of the part
     slots    { name: { x, y, mirror?, accepts:[partIds] } }   x,y = where the part's origin sits when placed
     steps    [{ t, label, caption, focus:{ key:'red'|'gold'|'green' } }]   t = seconds in the YouTube video
     video    { id, start, end }
     animate(t, dt, playing)   moves the machine for video time t
*/
(function () {
  const NS = 'http://www.w3.org/2000/svg';
  const SNAP = 48;

  function mount(cfg) {
    const svg = cfg.svg;
    const $ = (s) => document.querySelector(s);
    const ui = { label: $('#label'), caption: $('#caption'), hint: $('#hint'), run: $('#run'), help: $('#help'), steps: $('#steps') };
    const ghostLayer = svg.querySelector('#ghosts');
    const placed = {};          // partId -> slotName
    const filled = {};          // slotName -> partId
    let mode = 'build';         // build | ready | running | done
    let t = cfg.video.start, clockT0 = 0, clockStart = 0, lastFrame = 0, stepIdx = -1;
    let player = null, playerReady = false, playerPlaying = false, pausedByUser = false;
    let busy = false;           // true while "Build it for me" or "Pull it apart" is moving parts
    const startViewBox = svg.getAttribute('viewBox');
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;

    // "Pull it apart" sits next to "Build it for me" on every page
    const apartBtn = document.createElement('button');
    apartBtn.id = 'apart'; apartBtn.type = 'button'; apartBtn.textContent = 'Pull it apart'; apartBtn.disabled = true;
    ui.help.after(apartBtn);

    // ---- parts: remember each one's placed transform, then move it to the tray
    const parts = cfg.parts.map((p) => {
      const el = svg.getElementById(p.id);
      el.classList.add('part');
      return Object.assign({ el, pos: p.start.slice() }, p);
    });

    // ---- dashed outlines where the parts belong
    for (const [name, s] of Object.entries(cfg.slots)) {
      const src = svg.getElementById(s.accepts[0]).cloneNode(true);
      src.removeAttribute('id');
      src.querySelectorAll('[id]').forEach((n) => n.removeAttribute('id'));
      src.setAttribute('class', 'ghost');
      src.dataset.slot = name;
      src.setAttribute('transform', `translate(${s.x} ${s.y})${s.mirror ? ' scale(-1 1)' : ''}`);
      ghostLayer.appendChild(src);
    }
    // bigger invisible grab area, so thin parts are easy to drag with a finger
    parts.forEach((p) => {
      const b = p.el.getBBox(), pad = 22;
      const r = document.createElementNS(NS, 'rect');
      r.setAttribute('class', 'hit');
      r.setAttribute('x', b.x - pad); r.setAttribute('y', b.y - pad);
      r.setAttribute('width', b.width + 2 * pad); r.setAttribute('height', b.height + 2 * pad);
      p.el.insertBefore(r, p.el.firstChild);
    });
    const ghostOf = (slot) => ghostLayer.querySelector(`[data-slot="${slot}"]`);

    // ---- part names: a small label follows the pointer while hovering or dragging a part
    const tip = document.createElement('div');
    tip.className = 'part-tip'; tip.setAttribute('aria-hidden', 'true');
    document.body.appendChild(tip);
    const nameOf = (p) => p.name || p.id.replace(/[A-Z]$/, '').replace(/([a-z])([A-Z])/g, '$1 $2').replace(/^./, (c) => c.toUpperCase());
    let tipPart = null;
    function showTip(p, e) {
      tipPart = p; tip.textContent = nameOf(p);
      tip.style.left = e.clientX + 'px'; tip.style.top = e.clientY + 'px';
      tip.classList.add('on');
      tip.classList.toggle('flip', e.clientX + 24 + tip.offsetWidth > window.innerWidth - 8);
    }
    function hideTip() { tipPart = null; tip.classList.remove('on'); }
    parts.forEach((p) => {
      p.el.setAttribute('aria-label', nameOf(p));
      p.el.addEventListener('pointerenter', (e) => { if (e.pointerType !== 'touch') showTip(p, e); });
      p.el.addEventListener('pointermove', (e) => { if (tipPart === p) showTip(p, e); });
      p.el.addEventListener('pointerleave', () => { if (!drag && tipPart === p) hideTip(); });
    });
    window.addEventListener('scroll', hideTip, { passive: true });

    function setPos(p, x, y, mirror) {
      p.pos = [x, y];
      p.el.setAttribute('transform', `translate(${x} ${y})${mirror ? ' scale(-1 1)' : ''}`);
    }
    parts.forEach((p) => setPos(p, p.start[0], p.start[1]));

    // ---- dragging (mouse + touch through pointer events)
    function svgPoint(e) {
      const pt = svg.createSVGPoint(); pt.x = e.clientX; pt.y = e.clientY;
      return pt.matrixTransform(svg.getScreenCTM().inverse());
    }
    let drag = null;
    parts.forEach((p) => {
      p.el.addEventListener('pointerdown', (e) => {
        if (placed[p.id] || mode !== 'build' || busy) return;
        e.preventDefault();
        const q = svgPoint(e);
        drag = { p, dx: q.x - p.pos[0], dy: q.y - p.pos[1] };
        showTip(p, e);
        p.el.classList.add('dragging');
        p.el.parentNode.appendChild(p.el);          // on top of its layer
        svg.setPointerCapture?.(e.pointerId);
      });
    });
    svg.addEventListener('pointermove', (e) => {
      if (!drag) return;
      const q = svgPoint(e);
      setPos(drag.p, q.x - drag.dx, q.y - drag.dy);
      showTip(drag.p, e);
      // light up the outline it would snap to
      ghostLayer.querySelectorAll('.ghost').forEach((g) => g.style.opacity = '');
      const s = nearestSlot(drag.p, true);
      if (s) ghostOf(s).style.opacity = '0.2';
    });
    const endDrag = () => {
      if (!drag) return;
      const p = drag.p; drag = null;
      hideTip();
      p.el.classList.remove('dragging');
      ghostLayer.querySelectorAll('.ghost').forEach((g) => g.style.opacity = '');
      const ok = nearestSlot(p, true);
      if (ok) return place(p, ok);
      const wrong = nearestSlot(p, false);
      if (wrong) {
        ui.hint.textContent = p.hint;
        p.el.classList.add('shake');
        setTimeout(() => { p.el.classList.remove('shake'); setPos(p, p.start[0], p.start[1]); }, 360);
      }
    };
    svg.addEventListener('pointerup', endDrag);
    svg.addEventListener('pointercancel', endDrag);

    function nearestSlot(p, mustAccept) {
      let best = null, bd = SNAP;
      for (const [name, s] of Object.entries(cfg.slots)) {
        if (filled[name]) continue;
        if (mustAccept !== s.accepts.includes(p.id)) continue;
        const d = Math.hypot(p.pos[0] - s.x, p.pos[1] - s.y);
        if (d < bd) { bd = d; best = name; }
      }
      return best;
    }

    function place(p, slot) {
      const s = cfg.slots[slot];
      placed[p.id] = slot; filled[slot] = p.id;
      p.slotPos = { x: s.x, y: s.y, mirror: !!s.mirror };
      setPos(p, s.x, s.y, s.mirror);
      p.el.classList.add('placed');
      ghostOf(slot).style.display = 'none';
      ui.hint.textContent = '';
      updateBuild();
    }

    function updateBuild() {
      const left = parts.length - Object.keys(placed).length;
      apartBtn.disabled = busy || left === parts.length;
      if (left > 0) {
        if (busy) return;
        ui.label.textContent = 'Build it';
        ui.caption.textContent = `Drag the ${left === parts.length ? left : left + ' remaining'} part${left === 1 ? '' : 's'} into the dashed outlines.`;
        return;
      }
      mode = 'ready';
      if (cfg.builtViewBox) { svg.setAttribute('viewBox', cfg.builtViewBox); svg.querySelector('#tray')?.setAttribute('display', 'none'); }
      ui.label.textContent = 'Ready';
      ui.caption.textContent = 'It’s built! Press Run and watch it work.';
      ui.run.disabled = false; ui.help.disabled = true;
      ui.steps.querySelectorAll('button').forEach((b) => b.disabled = false);
    }

    // glide a part to (x, y) over ms with ease-in-out
    function glide(p, x, y, mirror, ms) {
      const [x0, y0] = p.pos;
      if (ms <= 0) { setPos(p, x, y, mirror); return Promise.resolve(); }
      return new Promise((res) => {
        const t0 = performance.now();
        const step = (now) => {
          const k = Math.min(1, (now - t0) / ms), e = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
          setPos(p, x0 + (x - x0) * e, y0 + (y - y0) * e, mirror);
          k < 1 ? requestAnimationFrame(step) : res();
        };
        requestAnimationFrame(step);
      });
    }
    function setBusy(b, helpText) {
      busy = b;
      ui.help.disabled = b || mode !== 'build';
      if (helpText) ui.help.textContent = helpText;
      apartBtn.disabled = b || Object.keys(placed).length === 0;
    }

    // "Build it for me": the parts go in one at a time, each with its name and where it goes, so you can follow it
    async function buildForMe(instant) {
      if (busy || mode !== 'build') return;
      const todo = parts.filter((p) => !placed[p.id]);
      if (instant || reduceMotion) {
        todo.forEach((p) => place(p, Object.keys(cfg.slots).find((n) => !filled[n] && cfg.slots[n].accepts.includes(p.id))));
        return;
      }
      setBusy(true, 'Building…');
      const total = parts.length;
      for (const p of todo) {
        const slot = Object.keys(cfg.slots).find((n) => !filled[n] && cfg.slots[n].accepts.includes(p.id));
        const s = cfg.slots[slot], g = ghostOf(slot);
        ui.label.textContent = `Part ${Object.keys(placed).length + 1} of ${total}`;
        ui.caption.textContent = p.hint || '';
        ui.hint.textContent = '';
        g.classList.add('target');
        p.el.classList.add('moving');
        p.el.parentNode.appendChild(p.el);
        await sleep(350);
        await glide(p, s.x, s.y, s.mirror, 900);
        p.el.classList.remove('moving');
        g.classList.remove('target');
        place(p, slot);
        await sleep(p === todo[todo.length - 1] ? 200 : 1100);   // time to read the line before the next part
      }
      setBusy(false, 'Build it for me');
      updateBuild();
    }
    ui.help.addEventListener('click', () => buildForMe(false));

    // "Pull it apart": stop, put every part back in the tray, and start over
    async function pullApart() {
      if (busy || Object.keys(placed).length === 0) return;
      if (playerReady && playerPlaying) player.pauseVideo();
      mode = 'build'; t = cfg.video.start; stepIdx = -1;
      focus(null);
      ui.steps.querySelectorAll('button').forEach((b) => { b.disabled = true; b.classList.remove('on'); });
      ui.run.disabled = true; ui.run.textContent = 'Run';
      if (startViewBox) svg.setAttribute('viewBox', startViewBox);
      svg.querySelector('#tray')?.removeAttribute('display');
      setBusy(true, 'Build it for me');
      ui.label.textContent = 'Pulling it apart';
      ui.caption.textContent = 'Every part goes back to the tray. Now try building it yourself!';
      ui.hint.textContent = '';
      cfg.animate(t, 0, mode);                     // put the moving bits of the drawing back at the start
      const back = parts.filter((p) => placed[p.id]).reverse();
      back.forEach((p) => {                        // free the slots first so the outlines come back
        const slot = placed[p.id];
        delete filled[slot]; delete placed[p.id];
        p.slotPos = null;
        p.el.classList.remove('placed');
        ghostOf(slot).style.display = '';
        setPos(p, p.pos[0], p.pos[1], cfg.slots[slot].mirror);
      });
      for (const p of back) {
        p.el.parentNode.appendChild(p.el);
        glide(p, p.start[0], p.start[1], false, reduceMotion ? 0 : 650);
        if (!reduceMotion) await sleep(140);
      }
      if (!reduceMotion) await sleep(700);
      setBusy(false);
      ui.help.disabled = false;
      updateBuild();
    }
    apartBtn.addEventListener('click', pullApart);

    // ---- part positions for the animation (episode moves parts by offsets from their slot)
    // move / turn a placed part relative to its slot: rot in degrees about the part's own origin
    cfg.moveSlot = (slot, dx = 0, dy = 0, rot = 0) => {
      const p = parts.find((q) => q.id === filled[slot]);
      if (!p || !p.slotPos) return;
      p.el.setAttribute('transform', `translate(${p.slotPos.x + dx} ${p.slotPos.y + dy})${rot ? ` rotate(${rot})` : ''}${p.slotPos.mirror ? ' scale(-1 1)' : ''}`);
    };
    cfg.isPlaced = (slot) => !!filled[slot];
    cfg.svgPoint = svgPoint;

    // ---- focus colours
    function focus(map) {
      svg.querySelectorAll('[data-f]').forEach((el) => {
        el.classList.remove('f-red', 'f-gold', 'f-green');
        const c = map && map[el.dataset.f];
        if (c) el.classList.add('f-' + c);
      });
    }

    // ---- step list
    cfg.steps.forEach((s, i) => {
      const li = document.createElement('li');
      const b = document.createElement('button');
      b.disabled = true;
      b.innerHTML = `<span>${s.name || s.label}</span><span>${fmt(s.t)}</span>`;
      b.addEventListener('click', () => start(s.t));
      li.appendChild(b); ui.steps.appendChild(li);
    });
    function fmt(s) { s = Math.floor(s); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; }

    function showStep(i) {
      if (i === stepIdx) return;
      stepIdx = i;
      const s = cfg.steps[i];
      ui.steps.querySelectorAll('button').forEach((b, j) => b.classList.toggle('on', j === i));
      if (!s) return;
      ui.label.textContent = s.label;
      ui.caption.textContent = s.caption;
      focus(s.focus);
    }

    // ---- run: the video and the drawing play together
    ui.run.addEventListener('click', () => start(cfg.video.start));
    function start(from) {
      if (mode === 'build') return;
      mode = 'running'; pausedByUser = false;
      t = from; clockStart = from; clockT0 = performance.now();
      stepIdx = -1; ui.hint.textContent = '';
      ui.run.textContent = 'Run again';
      if (playerReady) { player.seekTo(from, true); player.playVideo(); }
    }

    function frame(now) {
      const dt = lastFrame ? Math.min(0.1, (now - lastFrame) / 1000) : 0;
      lastFrame = now;
      if (mode === 'running') {
        if (playerReady && playerPlaying && isNaN(at)) {
          t = player.getCurrentTime(); clockStart = t; clockT0 = now;
        } else if (!pausedByUser) {
          t = clockStart + (now - clockT0) / 1000;
        }
        let i = -1;
        cfg.steps.forEach((s, j) => { if (t >= s.t) i = j; });
        showStep(i);
        if (t >= cfg.video.end) {
          mode = 'done';
          ui.label.textContent = cfg.outro.label;
          ui.caption.textContent = cfg.outro.caption;
          focus(null);
          ui.steps.querySelectorAll('button').forEach((b) => b.classList.remove('on'));
        }
      }
      cfg.animate(t, mode === 'running' && !pausedByUser ? dt : 0, mode);
      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
    updateBuild();

    // test mode: page.html?at=15 builds it and freezes the drawing at video time 15 s
    const at = parseFloat(new URLSearchParams(location.search).get('at'));
    if (!isNaN(at)) { buildForMe(true); mode = 'running'; t = at; clockStart = at; pausedByUser = true; }

    // ---- YouTube player (falls back to a thumbnail + link if it can't load)
    const box = $('#video');
    window.onYouTubeIframeAPIReady = () => {
      player = new YT.Player('player', {
        videoId: cfg.video.id,
        playerVars: { playsinline: 1, rel: 0, modestbranding: 1 },
        events: {
          onReady: () => { playerReady = true; box.querySelector('.fallback')?.remove(); if (mode === 'running') { player.seekTo(t, true); player.playVideo(); } },
          onError: (e) => { console.warn('youtube-error', e.data); playerReady = false; fallback(); },
          onStateChange: (e) => {
            playerPlaying = e.data === 1;
            if (e.data === 2 && mode === 'running') { pausedByUser = true; }
            if (e.data === 1) {
              pausedByUser = false;
              // pressing play on the video itself also runs the drawing, once it's built
              if (mode === 'ready' || mode === 'done') { mode = 'running'; stepIdx = -1; ui.run.textContent = 'Run again'; }
            }
          },
        },
      });
    };
    const tag = document.createElement('script');
    tag.src = 'https://www.youtube.com/iframe_api';
    tag.onerror = fallback;
    document.head.appendChild(tag);
    setTimeout(() => { if (!playerReady) fallback(); }, 15000);
    function fallback() {
      if (playerReady || box.querySelector('.fallback')) return;
      box.insertAdjacentHTML('beforeend', `<a class="fallback" href="https://youtube.com/shorts/${cfg.video.id}" target="_blank" rel="noopener">
        <img src="${cfg.video.poster}" alt=""><span>Watch the video on YouTube</span></a>`);
    }
  }

  window.SchematicPlay = { mount };
})();
