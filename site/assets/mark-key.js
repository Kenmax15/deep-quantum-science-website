/* Deep Quantum Science: the mark as a solid piece, lit by a light, like a wrench.
   The logo (adiabatic levels of the three-level Landau-Zener problem, g = 0.5) is extruded in cavalier
   perspective into a solid bar; a light above it shades the faces and casts its shadow on the floor.
   The light swings slowly (and follows the pointer), so the shadow moves like that of a tool on a bench.
   Drawn on every <canvas class="mark-key">; still with reduced motion. */
(function () {
  var canvases = document.querySelectorAll('canvas.mark-key');
  if (!canvases.length) return;
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var T0 = -4.6, T1 = 4.6, E0 = -3.4, E1 = 7.4, G = 0.5, NT = 120, TB = -2.7;

  function eig(t) {
    var a = 2 + t, c = 2 - t, q = (a + c) / 3, p1 = 2 * G * G;
    var p = Math.sqrt(((a - q) * (a - q) + q * q + (c - q) * (c - q) + 2 * p1) / 6);
    var b11 = (a - q) / p, b22 = -q / p, b33 = (c - q) / p, b = G / p;
    var r = Math.max(-1, Math.min(1, (b11 * (b22 * b33 - b * b) - b * (b * b33)) / 2));
    var phi = Math.acos(r) / 3, hi = q + 2 * p * Math.cos(phi), lo = q + 2 * p * Math.cos(phi + 2 * Math.PI / 3);
    return [lo, 3 * q - hi - lo, hi];
  }
  var ts = [], lv = [[], [], []];
  for (var i = 0; i <= NT; i++) { var t = T0 + (T1 - T0) * i / NT, e = eig(t); ts.push(t); for (var k = 0; k < 3; k++) lv[k].push(e[k]); }
  var eb = eig(TB)[1];

  function css(name, fallback) { var v = getComputedStyle(document.documentElement).getPropertyValue(name).trim(); return v || fallback; }
  function rgb(hex) { var m = hex.replace('#', ''); if (m.length === 3) m = m.replace(/./g, '$&$&'); var n = parseInt(m, 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; }
  function mix(c, d, f, a) { return 'rgba(' + c.map(function (x, j) { return Math.round(x + (d[j] - x) * f); }).join(',') + ',' + (a == null ? 1 : a) + ')'; }

  canvases.forEach(function (cv) {
    var ctx = cv.getContext('2d'), W = 0, H = 0, dpr = 1, visible = true, t0 = performance.now();
    var acc = [205, 255, 61], ink = [255, 255, 255], dark = false, lx = 0, tlx = 0;
    function colors() { acc = rgb(css('--mint', '#cdff3d')); ink = rgb(css('--text', '#ffffff')); dark = document.documentElement.dataset.theme !== 'light'; }
    function size() { dpr = Math.min(window.devicePixelRatio || 1, 2); var r = cv.getBoundingClientRect(); W = r.width; H = r.height; cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); }

    function draw(now) {
      var time = (now - t0) / 1000;
      lx += (tlx - lx) * 0.05;
      var light = (reduce ? -0.35 : 0.55 * Math.sin(time * 0.35)) + 0.9 * lx;     // horizontal position of the light, -1 .. 1
      var s = Math.min(W / 11.5, H / 15), bar = s * 0.62, depth = s * 1.35, ang = 38 * Math.PI / 180;
      var ox = W * 0.5 - (T0 + T1) / 2 * s - depth * Math.cos(ang) / 2, oy = H * 0.06 + E1 * s;
      function P(t, e) { return [ox + t * s, oy - e * s]; }
      var floor = oy - (E0 - 0.9) * s;                                     // the bench the piece lies above
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, H);
      ctx.lineCap = 'round'; ctx.lineJoin = 'round';
      function trace(k, dx, dy, sy) {                                         // one level as a path, shifted / squashed
        ctx.beginPath();
        for (var i = 0; i <= NT; i++) {
          var p = P(ts[i], lv[k][i]), y = sy ? floor - (floor - p[1]) * sy : p[1];
          var x = p[0] + (sy ? (floor - p[1]) * sy * light * 1.6 : 0);
          i ? ctx.lineTo(x + dx, y + dy) : ctx.moveTo(x + dx, y + dy);
        }
      }
      if (dark) {                                                            // a soft elliptical pool of light on the bench
        var R = W * 0.42; ctx.save(); ctx.translate(W * (0.5 + light * 0.25), floor); ctx.scale(1, 0.14);
        var gl = ctx.createRadialGradient(0, 0, 0, 0, 0, R);
        gl.addColorStop(0, mix(acc, [0, 0, 0], 0.1, 0.18)); gl.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = gl; ctx.fillRect(-R, -R, 2 * R, 2 * R); ctx.restore();
      }
      // 1. the shadow on the bench: the piece squashed onto the floor, pushed away from the light
      ctx.save(); ctx.filter = 'blur(' + Math.round(s * 0.35) + 'px)';
      ctx.strokeStyle = dark ? 'rgba(0,0,0,0.85)' : 'rgba(0,0,0,0.22)'; ctx.lineWidth = bar * 1.15;
      for (var k = 0; k < 3; k++) { trace(k, depth * 0.5, 0, 0.16); ctx.stroke(); }
      ctx.restore();
      // 2. the extruded body, from the back face to the front face (cavalier projection)
      var steps = Math.max(8, Math.round(depth / 1.5));
      for (var j = steps; j > 0; j--) {
        var d = depth * j / steps, dx = d * Math.cos(ang), dy = -d * Math.sin(ang);
        var lit = 0.5 + 0.35 * light * (j / steps - 0.5);                   // the side facing the light is brighter
        ctx.strokeStyle = mix(acc, [0, 0, 0], dark ? 0.62 - 0.18 * lit : 0.45 - 0.15 * lit); ctx.lineWidth = bar;
        for (var k = 0; k < 3; k++) { trace(k, dx, dy); ctx.stroke(); }
      }
      // 3. the front face, lit from above, with a highlight along its upper edge
      var gf = ctx.createLinearGradient(0, oy - E1 * s, 0, oy - E0 * s);
      gf.addColorStop(0, mix(acc, [255, 255, 255], 0.25)); gf.addColorStop(1, mix(acc, [0, 0, 0], 0.12));
      ctx.strokeStyle = gf; ctx.lineWidth = bar;
      for (var k = 0; k < 3; k++) { trace(k, 0, 0); ctx.stroke(); }
      ctx.strokeStyle = 'rgba(255,255,255,' + (0.28 + 0.2 * (1 - Math.abs(light))) + ')'; ctx.lineWidth = Math.max(1, bar * 0.12);
      for (var k = 0; k < 3; k++) { trace(k, -bar * 0.18 * light, -bar * 0.3); ctx.stroke(); }
      // 4. the state: a polished ball on E2, its highlight on the side of the light
      var b = P(TB, eb), rb = bar * 0.95;
      var gb = ctx.createRadialGradient(b[0] + rb * (0.45 * light - 0.2), b[1] - rb * 0.45, rb * 0.1, b[0], b[1], rb);
      gb.addColorStop(0, '#ffffff'); gb.addColorStop(0.5, mix(ink, [200, 200, 200], dark ? 0.1 : 0.6)); gb.addColorStop(1, mix(ink, [0, 0, 0], dark ? 0.55 : 0.2));
      ctx.fillStyle = gb; ctx.beginPath(); ctx.arc(b[0] - depth * 0.15, b[1] - rb * 0.25, rb, 0, 2 * Math.PI); ctx.fill();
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
    new MutationObserver(function () { colors(); dirty = true; if (reduce) draw(performance.now()); }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    addEventListener('resize', function () { size(); dirty = true; if (reduce) draw(performance.now()); });
    if ('IntersectionObserver' in window) new IntersectionObserver(function (e) { visible = e[0].isIntersecting; }).observe(cv);
    var zone = cv.parentElement;
    if (!reduce && zone && matchMedia('(pointer:fine)').matches) {
      zone.addEventListener('pointermove', function (ev) { var r = zone.getBoundingClientRect(); tlx = ((ev.clientX - r.left) / r.width - 0.5) * 1.2; });
      zone.addEventListener('pointerleave', function () { tlx = 0; });
    }
    if (reduce) draw(performance.now()); else requestAnimationFrame(loop);
  });
})();
