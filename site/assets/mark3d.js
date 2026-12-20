/* Deep Quantum Science: the mark in cavalier perspective.
   The logo is the adiabatic spectrum of the three-level Landau-Zener problem,
   H(t) = [[2+t, g, 0], [g, 0, g], [0, g, 2-t]].  Here the coupling g becomes the depth axis:
   the back slice (g = 0) is the diabatic crossing, the front slice (g = 0.5) is the logo, and the
   slices between show the gaps opening.  The ball is the state, following E2 through the crossings.
   Drawn on every <canvas class="mark3d">; answers the pointer; still with reduced motion. */
(function () {
  var canvases = document.querySelectorAll('canvas.mark3d');
  if (!canvases.length) return;
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var T0 = -4.6, T1 = 4.6, E0 = -3.4, E1 = 7.4, NT = 140;
  var SLICES = [0, 0.1, 0.2, 0.3, 0.4, 0.5];

  function eig(t, g) {                       // eigenvalues of the symmetric 3x3, sorted ascending
    var a = 2 + t, c = 2 - t, q = (a + c) / 3, p1 = 2 * g * g;
    var p2 = (a - q) * (a - q) + q * q + (c - q) * (c - q) + 2 * p1;
    var p = Math.sqrt(p2 / 6);
    var b11 = (a - q) / p, b22 = -q / p, b33 = (c - q) / p, b = g / p;
    var r = (b11 * (b22 * b33 - b * b) - b * (b * b33)) / 2;
    r = Math.max(-1, Math.min(1, r));
    var phi = Math.acos(r) / 3;
    var hi = q + 2 * p * Math.cos(phi), lo = q + 2 * p * Math.cos(phi + 2 * Math.PI / 3);
    return [lo, 3 * q - hi - lo, hi];
  }
  // precomputed spectrum, slice by slice
  var ts = [], spec = SLICES.map(function () { return []; });
  for (var i = 0; i <= NT; i++) {
    var t = T0 + (T1 - T0) * i / NT; ts.push(t);
    SLICES.forEach(function (g, k) { spec[k].push(eig(t, g)); });
  }

  function css(name, fallback) {
    var v = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
    return v || fallback;
  }

  canvases.forEach(function (cv) {
    var ctx = cv.getContext('2d'), W = 0, H = 0, dpr = 1, visible = true;
    var accent = '#cdff3d', ink = '#ffffff';
    var px = 0, py = 0, tx = 0, ty = 0, t0 = performance.now();
    function colors() { accent = css('--mint', '#cdff3d'); ink = css('--text', '#ffffff'); }
    function size() {
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      var r = cv.getBoundingClientRect(); W = r.width; H = r.height;
      cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    }
    function rgba(hex, a) {
      var m = hex.replace('#', ''); if (m.length === 3) m = m.replace(/./g, '$&$&');
      var n = parseInt(m, 16); return 'rgba(' + (n >> 16 & 255) + ',' + (n >> 8 & 255) + ',' + (n & 255) + ',' + a + ')';
    }
    function draw(now) {
      var time = (now - t0) / 1000;
      px += (tx - px) * 0.06; py += (ty - py) * 0.06;
      var alpha = (36 + (reduce ? 0 : 7 * Math.sin(time * 0.45)) + 14 * px) * Math.PI / 180;
      var depth = Math.min(W, H) * (0.42 + 0.1 * py);          // length of the g axis on screen
      var sx = (W - depth * Math.cos(alpha)) * 0.86 / (T1 - T0);
      var sy = (H - depth * Math.sin(alpha)) * 0.8 / (E1 - E0);
      var ox = W * 0.07, oy = H * 0.9;
      function P(t, e, k) {                                    // cavalier projection
        var d = depth * (SLICES.length - 1 - k) / (SLICES.length - 1);
        return [ox + (t - T0) * sx + d * Math.cos(alpha), oy - (e - E0) * sy - d * Math.sin(alpha)];
      }
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, H);
      ctx.lineJoin = ctx.lineCap = 'round';
      // ribs across the depth, every few samples
      ctx.lineWidth = 1; ctx.strokeStyle = rgba(accent, 0.13);
      for (var i = 0; i <= NT; i += 14) for (var lv = 0; lv < 3; lv++) {
        ctx.beginPath();
        SLICES.forEach(function (g, k) { var q = P(ts[i], spec[k][i][lv], k); k ? ctx.lineTo(q[0], q[1]) : ctx.moveTo(q[0], q[1]); });
        ctx.stroke();
      }
      // slices from the back (g = 0, the diabatic crossing) to the front (the logo)
      SLICES.forEach(function (g, k) {
        var front = k === SLICES.length - 1;
        if (k === 0) {
          ctx.setLineDash([4, 6]); ctx.lineWidth = 1.2; ctx.strokeStyle = rgba(ink, 0.35);
        } else {
          ctx.setLineDash([]); ctx.lineWidth = front ? 3.2 : 1.3;
          ctx.strokeStyle = rgba(accent, front ? 1 : 0.18 + 0.5 * k / SLICES.length);
        }
        for (var lv = 0; lv < 3; lv++) {
          ctx.beginPath();
          for (var i = 0; i <= NT; i++) { var q = P(ts[i], spec[k][i][lv], k); i ? ctx.lineTo(q[0], q[1]) : ctx.moveTo(q[0], q[1]); }
          ctx.stroke();
        }
      });
      ctx.setLineDash([]);
      // the state: a ball following E2 on the front slice, back and forth through the crossings
      var u = reduce ? 0.25 : 0.5 - 0.5 * Math.cos(time * 2 * Math.PI / 14);
      var fi = u * NT, i0 = Math.floor(fi), i1 = Math.min(NT, i0 + 1), f = fi - i0, kf = SLICES.length - 1;
      var tb = ts[i0] + (ts[i1] - ts[i0]) * f, eb = spec[kf][i0][1] + (spec[kf][i1][1] - spec[kf][i0][1]) * f;
      var b = P(tb, eb, kf);
      ctx.fillStyle = rgba(ink, 0.18); ctx.beginPath(); ctx.arc(b[0], b[1], 13, 0, 2 * Math.PI); ctx.fill();
      ctx.fillStyle = ink; ctx.beginPath(); ctx.arc(b[0], b[1], 6.5, 0, 2 * Math.PI); ctx.fill();
    }
    // the header's pause control sets data-motion="paused" on <html>: the clock stops and the drawing holds still
    var prev = 0, dirty = true;
    function loop(now) {
      var paused = document.documentElement.dataset.motion === 'paused';
      if (paused && prev) t0 += now - prev;
      prev = now;
      if (visible && !document.hidden && (!paused || dirty)) { draw(now); dirty = false; }
      if (!reduce) requestAnimationFrame(loop);
    }
    colors(); size();
    new MutationObserver(function () { colors(); dirty = true; }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'data-eff'] });
    addEventListener('resize', function () { size(); dirty = true; if (reduce) draw(performance.now()); });
    if ('IntersectionObserver' in window) new IntersectionObserver(function (e) { visible = e[0].isIntersecting; }).observe(cv);
    var zone = cv.parentElement;
    if (!reduce && zone && matchMedia('(pointer:fine)').matches) {
      zone.addEventListener('pointermove', function (ev) {
        var r = zone.getBoundingClientRect();
        tx = (ev.clientX - r.left) / r.width - 0.5; ty = (ev.clientY - r.top) / r.height - 0.5;
      });
      zone.addEventListener('pointerleave', function () { tx = ty = 0; });
    }
    requestAnimationFrame(loop);
  });
})();
