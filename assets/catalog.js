/* Home page catalog: search, filter by group, sort by release date or name. State lives in the URL
   (?q=&cat=&sort=) so the nav links and shared links open the same view. */
(() => {
  const { pages, cats, noun } = JSON.parse(document.getElementById('catalog-data').textContent);
  const [one, many] = noun || ['machine', 'machines'];     // what a page is on this site
  const grid = document.getElementById('cards'), count = document.getElementById('count');
  const q = document.getElementById('q'), sort = document.getElementById('sort');
  const chips = [...document.querySelectorAll('.chip')];
  const now = Date.now();
  const when = p => p.date ? Date.parse(p.date + ':00+06:00') : 0;     // Studio times are GMT+6
  const fmt = new Intl.DateTimeFormat(undefined, { month: 'short', day: 'numeric', year: 'numeric' });
  const fmtShort = new Intl.DateTimeFormat(undefined, { month: 'short', day: 'numeric' });
  const norm = s => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
  pages.forEach(p => { p.t = when(p); p.soon = p.t > now; p.hay = norm([p.title, p.sub, cats[p.cat], p.slug.replace(/-/g, ' ')].join(' ')); });

  const params = new URLSearchParams(location.search);
  let state = { q: params.get('q') || '', cat: cats[params.get('cat')] ? params.get('cat') : 'all',
                sort: ['new', 'old', 'az', 'za'].includes(params.get('sort')) ? params.get('sort') : 'new' };
  q.value = state.q; sort.value = state.sort;

  const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const byName = (a, b) => a.title.localeCompare(b.title);
  const order = {
    // newest first: out now (newest on top), then the ones still coming, soonest first
    new: (a, b) => (a.soon - b.soon) || (a.soon ? a.t - b.t : b.t - a.t),
    old: (a, b) => (a.soon - b.soon) || a.t - b.t,
    az: byName, za: (a, b) => byName(b, a),
  };

  function render() {
    const words = norm(state.q).split(/\s+/).filter(Boolean);
    const list = pages.filter(p => (state.cat === 'all' || p.cat === state.cat) && words.every(w => p.hay.includes(w)))
                      .sort(order[state.sort]);
    // not out yet: blurred thumbnail, no link (the page itself is closed until release)
    grid.innerHTML = list.map(p => p.soon ? `
      <div class="card locked" aria-label="${esc(p.title)}, coming ${fmtShort.format(p.t)}">
        <span class="thumb"><img src="${p.slug}/poster.jpg" alt="" loading="lazy" width="270" height="480"><span class="lock">Coming ${fmtShort.format(p.t)}</span></span>
        <span class="cat">${esc(cats[p.cat])}</span>
        <b>${esc(p.title)}</b><span class="sub">Not out yet</span>
        <span class="meta"><span class="soon">Coming ${fmtShort.format(p.t)}</span></span>
      </div>` : `
      <a class="card" href="${p.slug}/">
        <span class="thumb"><img src="${p.slug}/poster.jpg" alt="" loading="lazy" width="270" height="480"></span>
        <span class="cat">${esc(cats[p.cat])}</span>
        <b>${esc(p.title)}</b><span class="sub">${esc(p.sub)}</span>
        <span class="meta">${p.t ? fmt.format(p.t) : ''}</span>
      </a>`).join('') || (!pages.length ? `<div class="empty" style="grid-column:1/-1">The first ${many} are on their way.<br>Subscribe on YouTube to see them first.</div>` : `<div class="empty" style="grid-column:1/-1">No ${one} matches “${esc(state.q)}”.<br>
        <button type="button" id="clear">Show all ${many}</button></div>`);
    const clear = document.getElementById('clear');
    clear && clear.addEventListener('click', () => { state.q = ''; state.cat = 'all'; q.value = ''; sync(); });
    count.textContent = list.length === pages.length ? `${pages.length} ${many}` : `${list.length} of ${pages.length} ${many}`;
    chips.forEach(c => c.setAttribute('aria-pressed', c.dataset.cat === state.cat ? 'true' : 'false'));
  }

  function sync() {
    const p = new URLSearchParams();
    if (state.q) p.set('q', state.q);
    if (state.cat !== 'all') p.set('cat', state.cat);
    if (state.sort !== 'new') p.set('sort', state.sort);
    history.replaceState(null, '', (p.toString() ? '?' + p : location.pathname) + location.hash);
    render();
  }

  let timer;
  q.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(() => { state.q = q.value.trim(); sync(); }, 120); });
  sort.addEventListener('change', () => { state.sort = sort.value; sync(); });
  chips.forEach(c => c.addEventListener('click', () => { state.cat = c.dataset.cat; sync(); }));

  // nav links on this page (?cat=…#<anchor>) switch the filter without a reload
  document.querySelectorAll('.glass-nav a[href*="#' + many + '"]').forEach(a => a.addEventListener('click', e => {
    const u = new URL(a.href, location.href);
    if (u.pathname !== location.pathname) return;
    e.preventDefault();
    state.cat = cats[u.searchParams.get('cat')] ? u.searchParams.get('cat') : 'all';
    sync();
    document.getElementById(many).scrollIntoView({ behavior: 'smooth' });
  }));

  render();
})();
