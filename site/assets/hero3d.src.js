/* Deep Quantum Science, home hero: the time-dependent Schrödinger equation in 3D.
 *
 *   i ħ ∂ψ/∂t = Ĥ ψ
 *
 * Act 1, the arrival: the equation drives in from the left like a futuristic truck, its parts
 *   travelling in formation with speed lines behind them.
 * Act 2, the stop: it brakes hard. The body stops at once; the loose parts (the bar of ħ, the
 *   fraction bar, the hat of Ĥ, the bars of =) carry on by inertia, overshoot and spring back,
 *   and the whole formation dips forward like a braking vehicle.
 * Act 3, the movement: the parts keep working like a fine watch, on a one-second beat:
 *   the hat of Ĥ rocks like a pallet fork, the bar of ħ swings like a balance wheel, the two ∂
 *   step like gears, the bars of = escape in turn, the dot of i marks the seconds and the last ψ
 *   turns slowly like a tourbillon.
 *
 * Glyph outlines come from the site's own font (Alegreya Italic, OFL), extracted once into
 * GLYPHS below; ħ and Ĥ are built from h and H plus a separate bar and hat.
 * No animation with prefers-reduced-motion (one still frame), none off screen, none on phones.
 */
import * as THREE from './vendor/three.module.min.js';
import { RoomEnvironment } from './vendor/RoomEnvironment.js';

const GLYPHS = /*GLYPHS*/null;

const canvas = document.getElementById('hero3d');
if (canvas && GLYPHS) start();

function start() {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'low-power' });
  } catch (e) { canvas.remove(); return; }           // no WebGL: the page simply shows no animation
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.outputColorSpace = THREE.SRGBColorSpace;

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  const key = new THREE.DirectionalLight(0xffffff, 1.2); key.position.set(-6, 10, 14); scene.add(key);

  const camera = new THREE.PerspectiveCamera(26, 1, 0.1, 400);

  // ---------- materials (follow the light / dark theme of the site) ----------
  const steel = new THREE.MeshStandardMaterial({ metalness: 1, roughness: 0.26 });
  const accent = new THREE.MeshStandardMaterial({ metalness: 0.75, roughness: 0.3 });
  const streakMat = new THREE.LineBasicMaterial({ transparent: true, opacity: 0, depthWrite: false });
  function themeColors() {
    const root = document.documentElement;
    const light = root.getAttribute('data-eff') === 'light';
    const mint = getComputedStyle(root).getPropertyValue('--mint').trim() || '#92ffd8';
    steel.color.set(light ? '#2c2f52' : '#e4e9f6');
    accent.color.set(mint);
    streakMat.color.set(mint);
    renderOnce();
  }

  // ---------- geometry from the glyph outlines ----------
  const S = 0.01;                                    // font units -> world units (cap height about 6.5)
  const DEPTH = 120, BEVEL = 14;
  function glyphShapes(ch) {
    const p = new THREE.ShapePath();
    for (const c of GLYPHS.glyphs[ch].cmds) {
      const [o, ...v] = c;
      if (o === 'M') p.moveTo(v[0], v[1]);
      else if (o === 'L') p.lineTo(v[0], v[1]);
      else if (o === 'Q') p.quadraticCurveTo(v[0], v[1], v[2], v[3]);
      else if (o === 'C') p.bezierCurveTo(v[0], v[1], v[2], v[3], v[4], v[5]);
    }
    return p.toShapes(false);
  }
  function extrude(shapes) {
    return new THREE.ExtrudeGeometry(shapes, { depth: DEPTH, bevelEnabled: true, bevelThickness: BEVEL, bevelSize: BEVEL * 0.7, bevelSegments: 3, curveSegments: 10 });
  }
  function slab(x0, y0, w, h, slant = 0) {          // a bar, slanted like the italic letters
    const s = new THREE.Shape();
    s.moveTo(x0, y0); s.lineTo(x0 + w, y0); s.lineTo(x0 + w + slant, y0 + h); s.lineTo(x0 + slant, y0 + h); s.closePath();
    return [s];
  }
  function chevron(cx, y0, w, h, t) {               // the hat of Ĥ
    const s = new THREE.Shape();
    s.moveTo(cx - w / 2, y0); s.lineTo(cx - w / 2 + t, y0); s.lineTo(cx, y0 + h - t * 1.3); s.lineTo(cx + w / 2 - t, y0);
    s.lineTo(cx + w / 2, y0); s.lineTo(cx, y0 + h); s.closePath();
    return [s];
  }

  const group = new THREE.Group(); scene.add(group);
  const parts = [];
  // A part is a mesh whose pivot sits at its own centre, so it can turn in place.
  function addPart(name, shapes, mat, x, y, scale = 1, role = 'body') {
    const g = extrude(shapes);
    g.scale(S * scale, S * scale, S);
    g.computeBoundingBox();
    const c = new THREE.Vector3(); g.boundingBox.getCenter(c);
    g.translate(-c.x, -c.y, -c.z);
    const m = new THREE.Mesh(g, mat);
    const home = new THREE.Vector3(x * S + c.x, y * S + c.y, 0);
    m.position.copy(home);
    group.add(m);
    const p = { name, mesh: m, home, role, w: g.boundingBox.max.x - g.boundingBox.min.x };
    parts.push(p);
    return p;
  }
  const adv = (ch) => GLYPHS.glyphs[ch].adv;

  // Layout in font units: baseline y = 0, maths axis at y = 290.
  let x = 0;
  // i: stem and dot are two parts (the dot marks the seconds)
  const iShapes = glyphShapes('i').sort((a, b) => a.getPoints()[0].y - b.getPoints()[0].y);
  addPart('i', [iShapes[0]], steel, x, 0);
  addPart('i-dot', [iShapes[1]], accent, x, 0, 1, 'loose');
  x += adv('i') + 40;
  // ħ = h + bar
  addPart('h', glyphShapes('h'), steel, x, 0);
  addPart('hbar', slab(0, 0, 330, 52, 28), accent, x + 40, 545, 1, 'loose');
  x += adv('h') + 150;
  // fraction ∂ψ / ∂t
  const fs = 0.78, axis = 290;
  const numW = (adv('∂') + adv('ψ')) * fs, denW = (adv('∂') + adv('t')) * fs;
  const barW = Math.max(numW, denW) + 140;
  addPart('fracbar', slab(0, 0, barW, 46, 0), accent, x, axis - 23, 1, 'loose');
  const numBase = axis + 23 + 70 + 241 * fs;        // the descender of ψ clears the bar
  const denBase = axis - 23 - 70 - 741 * fs;        // the top of ∂ clears the bar
  let nx = x + (barW - numW) / 2;
  addPart('d-num', glyphShapes('∂'), steel, nx, numBase, fs); nx += adv('∂') * fs;
  addPart('psi-num', glyphShapes('ψ'), steel, nx, numBase, fs);
  let dx = x + (barW - denW) / 2;
  addPart('d-den', glyphShapes('∂'), steel, dx, denBase, fs); dx += adv('∂') * fs;
  addPart('t', glyphShapes('t'), steel, dx, denBase, fs);
  x += barW + 170;
  // =
  addPart('eq-top', slab(0, 0, 520, 46, 0), accent, x, axis + 70, 1, 'loose');
  addPart('eq-bot', slab(0, 0, 520, 46, 0), accent, x, axis - 116, 1, 'loose');
  x += 520 + 190;
  // Ĥ = H + hat
  addPart('H', glyphShapes('H'), steel, x, 0);
  addPart('hat', chevron(0, 0, 300, 120, 46), accent, x + 430, 715, 1, 'loose');
  x += adv('H') + 30;
  addPart('psi', glyphShapes('ψ'), steel, x, 0);
  x += adv('ψ');

  // centre the formation
  const box = new THREE.Box3().setFromObject(group);
  const ctr = new THREE.Vector3(); box.getCenter(ctr);
  for (const p of parts) { p.home.sub(ctr); p.mesh.position.copy(p.home); }
  const width = box.max.x - box.min.x, height = box.max.y - box.min.y;

  // speed lines behind the formation
  const streakGeo = new THREE.BufferGeometry();
  const LINES = 14, sPos = new Float32Array(LINES * 6), seeds = [];
  for (let k = 0; k < LINES; k++) seeds.push({ y: (Math.random() - 0.5) * height * 0.95, len: 6 + Math.random() * 14, z: (Math.random() - 0.5) * 2 });
  streakGeo.setAttribute('position', new THREE.BufferAttribute(sPos, 3));
  const streaks = new THREE.LineSegments(streakGeo, streakMat);
  group.add(streaks);

  // ---------- camera fit ----------
  function resize() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    const fitW = (width * 1.12) / 2 / Math.tan((camera.fov * Math.PI) / 360) / camera.aspect;
    const fitH = (height * 1.6) / 2 / Math.tan((camera.fov * Math.PI) / 360);
    camera.position.set(0, 0.6, Math.max(fitW, fitH));
    camera.lookAt(0, 0, 0);
    camera.updateProjectionMatrix();
    renderOnce();
  }

  // ---------- motion ----------
  const V = 60;                     // arrival speed, world units per second
  const T_STOP = 1.25;              // seconds from start to the hard stop
  const easeTick = (u) => (u >= 1 ? 1 : 1 - Math.pow(1 - u, 3) * Math.cos(u * 6));   // crisp tick with a small rebound
  const tick = (t, len = 0.14) => { const f = t - Math.floor(t); return Math.floor(t) + easeTick(Math.min(1, f / len)); };
  const spring = (tau, amp, w, z) => amp * Math.exp(-z * w * tau) * Math.sin(w * tau);

  let t0 = 0, running = false, visible = true, lastDraw = 0;
  const pointer = { x: 0, y: 0, tx: 0, ty: 0 };

  function pose(t) {
    const tau = t - T_STOP;                       // time since the stop
    const arriving = tau < 0;
    // the truck body: constant speed, then a stop with a short, stiff rebound
    const bodyX = arriving ? V * tau : spring(tau, V * 0.012, 34, 0.55);
    // the whole formation dips forward when braking, then rocks back
    group.rotation.z = arriving ? 0 : -spring(tau, 0.11, 9, 0.38);
    group.position.y = arriving ? Math.sin(t * 9) * 0.05 : 0;   // a light hover while driving
    const beat = Math.max(0, tau - 1.1);           // the watch starts once the load has settled
    const b = tick(beat);                          // stepped seconds
    const tock = Math.floor(beat) % 2 ? 1 : -1;    // alternates every second
    const settle = Math.min(1, Math.max(0, (tau - 0.9) / 0.6));   // blend from inertia into the movement

    for (const p of parts) {
      const m = p.mesh;
      m.position.copy(p.home);
      m.rotation.set(0, 0, 0);
      m.position.x += bodyX;
      if (!arriving && p.role === 'loose') {
        // loose parts carry on by inertia and spring back, each with its own stiffness
        const seed = p.name.length;
        m.position.x += spring(tau, V * 0.03 * (0.7 + (seed % 3) * 0.25), 15 + seed, 0.32);
        m.rotation.z += spring(tau, 0.25 * (seed % 2 ? 1 : -1), 12 + seed, 0.3);
      }
      if (beat <= 0) continue;
      switch (p.name) {
        case 'hat': {   // pallet fork: rocks left and right on every beat
          const prev = -tock, u = easeTick(Math.min(1, (beat % 1) / 0.12));
          m.rotation.z += settle * 0.17 * (prev + (tock - prev) * u);
          break;
        }
        case 'hbar':    // balance wheel: a smooth swing, one second each way
          m.rotation.z += settle * 0.32 * Math.sin(Math.PI * beat);
          m.rotation.y += settle * 0.5 * Math.sin(Math.PI * beat + 0.6);
          break;
        case 'd-num':   // gears: step on the beat, the two ∂ in opposite senses, within a small arc
          m.rotation.z += settle * 0.22 * Math.sin((Math.PI / 6) * b);
          break;
        case 'd-den':
          m.rotation.z -= settle * 0.22 * Math.sin((Math.PI / 6) * b);
          break;
        case 'eq-top':  // escapement: the bars of = advance in turn
        case 'eq-bot': {
          const sgn = p.name === 'eq-top' ? 1 : -1, u = easeTick(Math.min(1, (beat % 1) / 0.14));
          m.position.x += settle * 0.22 * sgn * (tock > 0 ? u : 1 - u);
          break;
        }
        case 'i-dot': { // marks the seconds: a short hop on every beat
          const f = beat % 1;
          m.position.y += settle * 0.32 * Math.max(0, Math.sin(Math.min(1, f / 0.22) * Math.PI));
          break;
        }
        case 'psi':     // tourbillon: one slow turn every 24 seconds
          m.rotation.y += settle * (beat / 24) * Math.PI * 2;
          break;
        case 'psi-num': // a gentle balance
          m.rotation.y += settle * 0.28 * Math.sin(Math.PI * beat * 0.5);
          break;
      }
    }

    // speed lines: trail behind while driving, rush forward and fade at the stop
    const left = -width / 2 + bodyX;
    const fade = arriving ? Math.min(1, (t / T_STOP) * 1.6) * 0.55 : Math.max(0, 0.55 * (1 - tau / 0.5));
    streakMat.opacity = fade;
    streaks.visible = fade > 0.01;
    if (streaks.visible) {
      for (let k = 0; k < LINES; k++) {
        const s = seeds[k], run = arriving ? 0 : tau * V * 0.5;
        const x1 = left - 0.6 + run - (k % 3) * 0.8, x0 = x1 - s.len * (arriving ? 1 : Math.max(0, 1 - tau / 0.5));
        sPos.set([x0, s.y, s.z, x1, s.y, s.z], k * 6);
      }
      streakGeo.attributes.position.needsUpdate = true;
    }

    // the formation leans gently toward the pointer
    pointer.x += (pointer.tx - pointer.x) * 0.06; pointer.y += (pointer.ty - pointer.y) * 0.06;
    group.rotation.y = pointer.x * 0.22;
    group.rotation.x = -pointer.y * 0.12;
  }

  function renderOnce() { renderer.render(scene, camera); }
  function frame(now) {
    if (!running) return;
    requestAnimationFrame(frame);
    if (!visible || document.hidden) return;
    if (now - lastDraw < 15) return;
    lastDraw = now;
    pose((now - t0) / 1000);
    renderOnce();
  }

  resize();
  themeColors();
  addEventListener('resize', resize);
  new MutationObserver(themeColors).observe(document.documentElement, { attributes: true, attributeFilter: ['data-eff', 'data-theme'] });

  if (reduce) { pose(T_STOP + 3); renderOnce(); return; }   // one still frame in the final pose
  if (/[?&]hero3d=test\b/.test(location.search)) {          // for checking the motion frame by frame
    window.__hero3d = { at(t) { pose(t); renderOnce(); } };
    return;
  }

  canvas.closest('.hero').addEventListener('pointermove', (e) => {
    const r = canvas.getBoundingClientRect();
    pointer.tx = Math.max(-1, Math.min(1, (e.clientX - (r.left + r.width / 2)) / r.width));
    pointer.ty = Math.max(-1, Math.min(1, (e.clientY - (r.top + r.height / 2)) / r.height));
  });
  canvas.closest('.hero').addEventListener('pointerleave', () => { pointer.tx = 0; pointer.ty = 0; });
  if ('IntersectionObserver' in window) new IntersectionObserver((e) => { visible = e[0].isIntersecting; }).observe(canvas);

  pose(0); renderOnce();
  t0 = performance.now(); running = true;
  requestAnimationFrame(frame);
}
