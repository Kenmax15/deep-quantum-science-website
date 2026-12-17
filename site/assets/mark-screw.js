/* Deep Quantum Science: the mark as a screw.
   Each adiabatic level E_k(t) of the three-level Landau-Zener problem,
   H(t) = [[2+t, g, 0], [g, 0, g], [0, g, 2-t]], g = 0.5,
   carries the dynamical phase phi_k(t) = -∫ (E_k - 2) dt.  Drawn as (t, r_k cos phi_k, r_k sin phi_k),
   each level becomes a thread around the time axis whose pitch follows its energy: the thread tightens
   where the level is far from the centre and relaxes through the avoided crossings.  The ball is the
   state on E2.  Turning the screw is the time evolution, e^{-iEt}.  Drawn on <canvas class="mark-screw">. */
(function () {
  var canvases = document.querySelectorAll('canvas.mark-screw');
  if (!canvases.length) return;
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var T0 = -4.6, T1 = 4.6, G = 0.5, NT = 700, S = 1.25;
  var RADII = [1.0, 0.66, 0.36];            // E1 outside, E2 between, E3 inside

  function eig(t) {
    var a = 2 + t, c = 2 - t, q = (a + c) / 3, p1 = 2 * G * G;
    var p = Math.sqrt(((a - q) * (a - q) + q * q + (c - q) * (c - q) + 2 * p1) / 6);
    var b11 = (a - q) / p, b22 = -q / p, b33 = (c - q) / p, b = G / p;
    var r = Math.max(-1, Math.min(1, (b11 * (b22 * b33 - b * b) - b * (b * b33)) / 2));
    var phi = Math.acos(r) / 3, hi = q + 2 * p * Math.cos(phi), lo = q + 2 * p * Math.cos(phi + 2 * Math.PI / 3);
    return [lo, 3 * q - hi - lo, hi];
  }
  var ts = [], ph = [[0], [0], [0]], prev = eig(T0);
  for (var i = 0; i <= NT; i++) {
    var t = T0 + (T1 - T0) * i / NT, e = eig(t); ts.push(t);
    if (i) for (var k = 0; k < 3; k++) ph[k].push(ph[k][i - 1] - S * 0.5 * (e[k] + prev[k] - 4) * (T1 - T0) / NT);
    prev = e;
  }
  function taper(t) { var u = (t - (T1 - 1.8)) / 1.8; return u <= 0 ? 1 : 1 - 0.85 * u * u; }   // the screw narrows to its tip
  function css(name, fallback) {
    var v = getComputedStyle(document.documentElement).getPropertyValue(name).trim(); return v || fallback;
  }
  function rgba(hex, a) {
    var m = hex.replace('#', ''); if (m.length === 3) m = m.replace(/./g, '$&$&');
    var n = parseInt(m, 16); return 'rgba(' + (n >> 16 & 255) + ',' + (n >> 8 & 255) + ',' + (n & 255) + ',' + a + ')';
  }

  canvases.forEach(function (cv) {
    var ctx = cv.getContext('2d'), W = 0, H = 0, dpr = 1, visible = true;
    var accent = '#cdff3d', ink = '#ffffff', px = 0, py = 0, tx = 0, ty = 0, t0 = performance.now(), turn = 0, last = t0;
    function colors() { accent = css('--mint', '#cdff3d'); ink = css('--text', '#ffffff'); }
    function size() {
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      var r = cv.getBoundingClientRect(); W = r.width; H = r.height;
      cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    }
    function draw(now) {
      var time = (now - t0) / 1000, dt = Math.min(0.05, (now - last) / 1000); last = now;
      px += (tx - px) * 0.06; py += (ty - py) * 0.06;
      if (!reduce) turn += dt * (0.55 + 0.9 * px);                   // the screw turns: time evolution
      var alpha = (32 + 10 * py) * Math.PI / 180, kz = 0.55;           // oblique (cavalier-like) view of the depth axis
      var R = Math.min(H * 0.3, W * 0.13), L = W * 0.8, ox = W * 0.14, oy = H * 0.52;
      function P(t, y, z) {
        return [ox + (t - T0) / (T1 - T0) * L + z * R * kz * Math.cos(alpha), oy - y * R - z * R * kz * Math.sin(alpha)];
      }
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, H);
      ctx.lineCap = ctx.lineJoin = 'round';
      // the core and the envelope of the screw
      ctx.lineWidth = 1; ctx.strokeStyle = rgba(ink, 0.25); ctx.setLineDash([4, 6]);
      var a = P(T0, 0, 0), b = P(T1, 0, 0); ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
      ctx.setLineDash([]); ctx.strokeStyle = rgba(accent, 0.12);
      [1, -1].forEach(function (sg) {                               // outline of the shank, narrowing to the tip
        ctx.beginPath();
        for (var i = 0; i <= NT; i += 10) { var q = P(ts[i], sg * 1.08 * taper(ts[i]), 0); i ? ctx.lineTo(q[0], q[1]) : ctx.moveTo(q[0], q[1]); }
        ctx.stroke();
      });
      // the head: a hexagonal prism before t = T0, turning with the screw
      var HR = 1.55, HW = 0.55;
      function hex(t0) { var pts = []; for (var j = 0; j < 6; j++) { var th = turn + j * Math.PI / 3; pts.push(P(t0, HR * Math.cos(th), HR * Math.sin(th))); } return pts; }
      var back = hex(T0 - HW), fr = hex(T0);
      ctx.strokeStyle = rgba(accent, 0.55); ctx.lineWidth = 1.4;
      [back, fr].forEach(function (h) { ctx.beginPath(); h.forEach(function (q, j) { j ? ctx.lineTo(q[0], q[1]) : ctx.moveTo(q[0], q[1]); }); ctx.closePath(); ctx.stroke(); });
      for (var j = 0; j < 6; j++) { ctx.beginPath(); ctx.moveTo(back[j][0], back[j][1]); ctx.lineTo(fr[j][0], fr[j][1]); ctx.stroke(); }
      ctx.strokeStyle = rgba(accent, 0.12); ctx.lineWidth = 1;
      // threads: back halves first (dim), then front halves (bright)
      [-1, 1].forEach(function (side) {
        for (var k = 0; k < 3; k++) {
          var r = RADII[k], front = side > 0;
          ctx.strokeStyle = k === 1 ? rgba(accent, front ? 1 : 0.28) : rgba(accent, front ? 0.7 : 0.16);
          ctx.lineWidth = (k === 1 ? 3 : 1.8) * (front ? 1 : 0.8);
          ctx.beginPath(); var open = false;
          for (var i = 0; i <= NT; i++) {
            var th = ph[k][i] + turn, z = Math.sin(th);
            if ((z >= 0) === front) {
              var rr = r * taper(ts[i]), q = P(ts[i], rr * Math.cos(th), rr * z);
              open ? ctx.lineTo(q[0], q[1]) : ctx.moveTo(q[0], q[1]); open = true;
            } else open = false;
          }
          ctx.stroke();
        }
      });
      // the state on E2, moving along the axis and through the crossings
      var u = reduce ? 0.3 : 0.5 - 0.5 * Math.cos(time * 2 * Math.PI / 16);
      var fi = u * NT, i0 = Math.floor(fi), i1 = Math.min(NT, i0 + 1), f = fi - i0;
      var tb = ts[i0] + (ts[i1] - ts[i0]) * f, thb = ph[1][i0] + (ph[1][i1] - ph[1][i0]) * f + turn;
      var rb = RADII[1] * taper(tb), bp = P(tb, rb * Math.cos(thb), rb * Math.sin(thb)), lit = Math.sin(thb) >= 0;
      ctx.fillStyle = rgba(ink, lit ? 0.2 : 0.08); ctx.beginPath(); ctx.arc(bp[0], bp[1], 13, 0, 2 * Math.PI); ctx.fill();
      ctx.fillStyle = lit ? ink : rgba(ink, 0.45); ctx.beginPath(); ctx.arc(bp[0], bp[1], 6.5, 0, 2 * Math.PI); ctx.fill();
    }
    function loop(now) { if (visible && !document.hidden) draw(now); else last = now; if (!reduce) requestAnimationFrame(loop); }
    colors(); size();
    new MutationObserver(colors).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'data-eff'] });
    addEventListener('resize', function () { size(); if (reduce) draw(performance.now()); });
    if ('IntersectionObserver' in window) new IntersectionObserver(function (e) { visible = e[0].isIntersecting; }).observe(cv);
    var zone = cv.parentElement;
    if (!reduce && zone && matchMedia('(pointer:fine)').matches) {
      zone.addEventListener('pointermove', function (ev) {
        var rc = zone.getBoundingClientRect(); tx = (ev.clientX - rc.left) / rc.width - 0.5; ty = (ev.clientY - rc.top) / rc.height - 0.5;
      });
      zone.addEventListener('pointerleave', function () { tx = ty = 0; });
    }
    requestAnimationFrame(loop);
  });
})();
