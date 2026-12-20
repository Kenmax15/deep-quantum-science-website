/* Deep Quantum Science — shows where you are in the top navigation.
 * • Links to another page are marked when you are on that page (e.g. "Blog"
 *   on every article).
 * • Links to a section of the current page are marked while that section is
 *   on screen, and immediately when clicked.
 */
(function () {
  'use strict';
  var links = Array.prototype.slice.call(document.querySelectorAll('.nav .links a'));
  if (!links.length) return;
  var here = location.pathname.replace(/\/index(\.html)?$/, '/').replace(/\.html$/, '');
  var sections = [];

  links.forEach(function (a) {
    var u = new URL(a.getAttribute('href'), location.href);
    var path = u.pathname.replace(/\/index(\.html)?$/, '/').replace(/\.html$/, '');
    if (u.hash && path === here) {
      var el = document.getElementById(decodeURIComponent(u.hash.slice(1)));
      if (el) sections.push({ a: a, el: el });
    } else if (!u.hash && path !== '/' && (here === path || (path.slice(-1) === '/' && here.indexOf(path) === 0))) {
      a.setAttribute('aria-current', 'page');
    }
  });
  if (!sections.length) return;

  var current = null;
  function mark(a) {
    if (current === a) return;
    sections.forEach(function (s) { s.a.classList.toggle('active', s.a === a); if (s.a === a) s.a.setAttribute('aria-current', 'location'); else s.a.removeAttribute('aria-current'); });
    current = a;
  }
  function update() {
    var line = window.innerHeight * 0.35, best = null;
    sections.forEach(function (s) {
      var r = s.el.getBoundingClientRect();
      if (r.top <= line && r.bottom > line) best = s.a;
    });
    // near the bottom of the page the last section wins
    if (!best && window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4) best = sections[sections.length - 1].a;
    mark(best);
  }
  var ticking = false;
  window.addEventListener('scroll', function () {
    if (!ticking) { ticking = true; requestAnimationFrame(function () { ticking = false; update(); }); }
  }, { passive: true });
  window.addEventListener('resize', update);
  sections.forEach(function (s) { s.a.addEventListener('click', function () { mark(s.a); }); });
  update();
})();

/* Mobile menu for pages whose menu button carries data-menu="auto"
 * (blog and manuscript pages; the home page wires its own). */
(function () {
  'use strict';
  var nav = document.querySelector('.nav'), btn = document.getElementById('menu-toggle');
  if (!nav || !btn || btn.getAttribute('data-menu') !== 'auto') return;
  function set(o) { nav.classList.toggle('open', o); btn.setAttribute('aria-expanded', String(o)); }
  btn.addEventListener('click', function () { set(!nav.classList.contains('open')); });
  Array.prototype.forEach.call(document.querySelectorAll('#nav-links a'), function (a) { a.addEventListener('click', function () { set(false); }); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && nav.classList.contains('open')) { set(false); btn.focus(); } });
  document.addEventListener('click', function (e) { if (nav.classList.contains('open') && !nav.contains(e.target)) set(false); });
  if (window.matchMedia) matchMedia('(min-width:1181px)').addEventListener('change', function (e) { if (e.matches) set(false); });
  var t2 = document.getElementById('theme-toggle-2'), t1 = document.getElementById('theme-toggle');
  if (t2 && t1) t2.addEventListener('click', function () { t1.click(); });
})();

/* Navigation motion (desktop, fine pointer, motion allowed):
 * • one mint line glides to the tab the cursor approaches, and rests on the current section;
 * • the tab's label leans a few pixels toward the cursor. The tab itself never moves,
 *   so it never slides out from under the pointer. */
(function () {
  'use strict';
  var box = document.querySelector('.nav .links');
  if (!box || !window.matchMedia) return;
  var mq = matchMedia('(min-width:1181px) and (hover:hover) and (pointer:fine) and (prefers-reduced-motion:no-preference)');
  var links = Array.prototype.slice.call(box.querySelectorAll(':scope > a:not(.links-contact)'));
  if (!links.length) return;
  var css = document.createElement('style');
  css.textContent =
    '.nav .links.has-glide{position:relative}' +
    '.nav .links .nav-lean{display:inline-block;transition:transform 220ms cubic-bezier(.16,1,.3,1)}' +
    '.nav .links .nav-glide{display:none}' +
    '.nav .links.has-glide .nav-glide{display:block;position:absolute;left:0;bottom:-11px;height:4px;width:0;border-radius:2px;background:var(--mint);box-shadow:none;opacity:0;pointer-events:none;' +
      'transition:transform 320ms cubic-bezier(.16,1,.3,1),width 320ms cubic-bezier(.16,1,.3,1),opacity 180ms ease}' +
    '.nav .links.has-glide > a.active::after,.nav .links.has-glide > a[aria-current]::after{opacity:0}' +
    '.nav .links.has-glide > a{transition:color 180ms ease}';
  document.head.appendChild(css);
  var line = document.createElement('span');
  line.className = 'nav-glide'; line.setAttribute('aria-hidden', 'true');
  box.appendChild(line);
  links.forEach(function (a) {
    if (a.querySelector(':scope > .nav-lean')) return;
    var s = document.createElement('span'); s.className = 'nav-lean';
    while (a.firstChild) s.appendChild(a.firstChild);
    a.appendChild(s);
  });
  var target = null, raf = 0, px = 0, py = 0, inside = false;
  function rest() { return box.querySelector(':scope > a.active, :scope > a[aria-current]'); }
  function place(a) {
    if (!a) { line.style.opacity = '0'; return; }
    var b = box.getBoundingClientRect(), r = a.getBoundingClientRect();
    line.style.width = (r.width + 20) + 'px';
    line.style.transform = 'translateX(' + (r.left - b.left - 10) + 'px)';
    line.style.opacity = '1';
  }
  function frame() {
    raf = 0;
    var best = null, bestD = 1e9, bdx = 0, bdy = 0;
    links.forEach(function (a) {
      var r = a.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height / 2;
      var dx = px - cx, dy = py - cy, d = Math.hypot(dx / (r.width / 2 + 28), dy / (r.height / 2 + 18));
      if (inside && d < 1 && d < bestD) { bestD = d; best = a; bdx = dx; bdy = dy; }
    });
    // only the nearest tab leans, so neighbours never drift toward each other
    links.forEach(function (a) {
      a.firstElementChild.style.transform = a === best
        ? 'translate(' + Math.max(-4, Math.min(4, bdx * 0.12)).toFixed(2) + 'px,' + Math.max(-2, Math.min(2, bdy * 0.12)).toFixed(2) + 'px)' : '';
    });
    target = best;
    place(target || rest());
  }
  function on(e) { px = e.clientX; py = e.clientY; inside = true; if (!raf) raf = requestAnimationFrame(frame); }
  function off() { inside = false; if (!raf) raf = requestAnimationFrame(frame); }
  function enable(onoff) {
    box.classList.toggle('has-glide', onoff);
    var nav = box.closest('.nav') || box;
    if (onoff) { nav.addEventListener('pointermove', on); nav.addEventListener('pointerleave', off); place(rest()); }
    else { nav.removeEventListener('pointermove', on); nav.removeEventListener('pointerleave', off); links.forEach(function (a) { a.firstElementChild.style.transform = ''; }); }
  }
  enable(mq.matches);
  mq.addEventListener('change', function (e) { enable(e.matches); });
  // follow the current section while scrolling, and keyboard focus
  new MutationObserver(function () { if (mq.matches && !target) place(rest()); }).observe(box, { subtree: true, attributes: true, attributeFilter: ['class', 'aria-current'] });
  box.addEventListener('focusin', function (e) { if (mq.matches && links.indexOf(e.target) >= 0) place(e.target); });
  box.addEventListener('focusout', function () { if (mq.matches) place(target || rest()); });
  window.addEventListener('resize', function () { if (mq.matches) place(target || rest()); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { if (mq.matches) place(rest()); });
})();

/* Scroll reveal: blocks below the fold rise into place as they enter the screen, siblings one after another.
   Content already on screen is never hidden; nothing happens with reduced motion or without IntersectionObserver. */
(function () {
  if (!('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var SEL = ['main section h2', '.sec-head', '.label + h2', '.prodcard', '.axis-row', '.svc4 > article', '.roadmap li',
    '.ins', '.works tbody tr', '.duo > *', '.lab', '.bench', '.pub', '.tool', '.offer', '.post', '.prose > *',
    '.steps > li', '.faq details', 'a.card', 'article.card', '.cols > *', '.grid > article', 'main figure'].join(',');
  var vh = window.innerHeight;
  var items = Array.prototype.filter.call(document.querySelectorAll(SEL), function (el) {
    return !el.closest('.hero, .p-head, .nav, footer, .prod-rail') && el.getBoundingClientRect().top > vh * 0.92;
  });
  // Browsers with scroll-driven animations run the reveal in CSS (site.css, .rv-sda), off the main thread:
  // each block rises over its first ~220 px of scrolling, siblings a little later. Others keep this observer.
  // A block inside its own scroll box (a wide table's scroller) would follow that box, not the page: it keeps the observer.
  var native = window.CSS && CSS.supports && CSS.supports('(animation-timeline: view()) and (animation-range: entry)');
  function inScroller(el) {
    for (var a = el.parentElement; a && a !== document.body; a = a.parentElement) {
      var cs = getComputedStyle(a);
      if (/(auto|scroll|hidden)/.test(cs.overflowX + cs.overflowY)) return true;
    }
    return false;
  }
  items = items.filter(function (el) {
    var i = 0, s = el.previousElementSibling;
    while (s && i < 5) { if (items.indexOf(s) >= 0) i++; s = s.previousElementSibling; }
    if (native && !inScroller(el)) { el.style.setProperty('--rv-i', i); el.classList.add('rv-sda'); return false; }
    el.style.setProperty('--rv-delay', (i * 70) + 'ms');
    el.classList.add('rv');
    return true;
  });
  if (!items.length) return;
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('rv-in'); io.unobserve(e.target); } });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
  items.forEach(function (el) { io.observe(el); });
})();

/* Figures count up and line icons draw themselves the first time they come into view. */
(function () {
  if (!('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var figs = document.querySelectorAll('.fact b');
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      if (!e.isIntersecting) return; io.unobserve(e.target);
      var el = e.target, end = parseInt(el.textContent, 10); if (!(end > 0)) return;
      var t0 = performance.now(), dur = 1400;
      (function tick(now) {
        var k = Math.min(1, (now - t0) / dur), v = Math.round(end * (1 - Math.pow(1 - k, 4)));
        el.textContent = String(v); if (k < 1) requestAnimationFrame(tick);
      })(t0);
    });
  }, { threshold: 0.6 });
  Array.prototype.forEach.call(figs, function (f) { io.observe(f); });
  var icons = document.querySelectorAll('.strip svg');
  Array.prototype.forEach.call(icons, function (svg, i) {
    svg.querySelectorAll('path,ellipse,circle').forEach(function (n) {
      var L = 0; try { L = n.getTotalLength(); } catch (e) {}
      if (L) { n.style.strokeDasharray = L; n.style.strokeDashoffset = L; n.style.transition = 'stroke-dashoffset 1300ms cubic-bezier(.65,0,.35,1) ' + (250 + i * 160) + 'ms'; }
    });
  });
  var io2 = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { io2.unobserve(e.target); e.target.querySelectorAll('path,ellipse,circle').forEach(function (n) { n.style.strokeDashoffset = '0'; }); } });
  }, { threshold: 0.5 });
  Array.prototype.forEach.call(icons, function (svg) { io2.observe(svg); });
})();

/* Theme and motion, on every page.
 * • <meta name="color-scheme"> (written into <head> by the build, with the stored choice) follows the
 *   light / dark switch, so the browser's own scrollbars and form controls match; a switch made in
 *   another tab is followed too.
 * • A pause / play button sits on every animated header (WCAG 2.2.2): it stops the wave, the logo
 *   drawings and the hero figure's slow zoom on all pages, and the choice is kept. With reduced
 *   motion the headers are already still, so no button is shown. */
(function () {
  'use strict';
  var root = document.documentElement;
  function scheme() {
    var t = root.dataset.theme === 'light' ? 'light' : 'dark';
    var m = document.querySelector('meta[name="color-scheme"]'); if (m) m.content = t;
    var c = document.querySelector('meta[name="theme-color"]'); if (c) c.content = t === 'light' ? '#ffffff' : '#0b0b0c';
  }
  scheme();
  new MutationObserver(scheme).observe(root, { attributes: true, attributeFilter: ['data-theme'] });
  addEventListener('storage', function (e) {
    if (e.key === 'dqs-theme') {
      if (e.newValue === 'light' || e.newValue === 'dark') root.dataset.theme = e.newValue; else delete root.dataset.theme;
      root.dataset.eff = root.dataset.theme === 'light' ? 'light' : 'dark';
    }
    if (e.key === 'dqs-motion') { if (e.newValue === 'paused') root.dataset.motion = 'paused'; else delete root.dataset.motion; }
  });

  if (!window.matchMedia || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var label = function (en, de) { return '<span class="mvh"><span class="en">' + en + '</span><span class="de">' + de + '</span></span>'; };
  Array.prototype.forEach.call(document.querySelectorAll('.p-head, .hero'), function (h) {
    if (!h.querySelector('#wave, canvas.mark3d, .hero-fig') || h.querySelector('.motion-btn')) return;
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'motion-btn';
    b.innerHTML = '<span class="m-pause"><svg viewBox="0 0 14 14" aria-hidden="true"><path d="M4 2.5v9M10 2.5v9" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>' + label('Pause animation', 'Animation anhalten') + '</span>' +
      '<span class="m-play"><svg viewBox="0 0 14 14" aria-hidden="true"><path d="M4.2 2.3v9.4L11.8 7z" fill="currentColor"/></svg>' + label('Play animation', 'Animation abspielen') + '</span>';
    b.addEventListener('click', function () {
      var stop = root.dataset.motion !== 'paused';
      if (stop) root.dataset.motion = 'paused'; else delete root.dataset.motion;
      try { if (stop) localStorage.setItem('dqs-motion', 'paused'); else localStorage.removeItem('dqs-motion'); } catch (e) {}
    });
    h.appendChild(b);
  });
})();
