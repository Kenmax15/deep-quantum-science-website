/* Built from hero3d.src.js by tools/build_hero3d.py: do not edit by hand. */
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

const GLYPHS = {"upm":1000,"glyphs":{"i":{"adv":272,"cmds":[["M",150,79],["Q",157,79,169.5,89.0],["Q",182,99,223,134],["L",237,133],["L",252,104],["Q",214,63,184.5,37.5],["Q",155,12,134.0,0.0],["Q",113,-12,98,-12],["Q",61,-12,61,29],["Q",76,117,87.0,188.5],["Q",98,260,104.0,306.5],["Q",110,353,110,362],["Q",110,384,101.0,393.0],["Q",92,402,70,402],["L",32,402],["L",40,449],["Q",62,449,92.5,450.0],["Q",123,451,155.0,453.0],["Q",187,455,214,456],["L",224,443],["Q",209,392,194.0,328.0],["Q",179,264,166.5,200.0],["Q",154,136,146,83],["Z"],["M",171,567],["Q",145,567,133.0,582.5],["Q",121,598,121,619],["Q",121,651,142.5,673.0],["Q",164,695,196,695],["Q",221,695,233.5,679.5],["Q",246,664,246,643],["Q",246,611,224.5,589.0],["Q",203,567,171,567],["Z"]]},"h":{"adv":497,"cmds":[["M",363,79],["Q",367,79,373.5,83.0],["Q",380,87,394.0,98.5],["Q",408,110,436,135],["L",451,133],["L",465,104],["Q",425,64,395.5,38.5],["Q",366,13,345.5,1.0],["Q",325,-11,311,-11],["Q",273,-11,273,24],["Q",273,41,280.0,70.5],["Q",287,100,298.0,135.0],["Q",309,170,320.0,206.0],["Q",331,242,338.5,272.5],["Q",346,303,346,322],["Q",346,339,337.5,350.0],["Q",329,361,315,361],["Q",296,361,268.0,327.5],["Q",240,294,208.0,235.5],["Q",176,177,144,99],["L",133,20],["Q",133,15,119.0,8.0],["Q",105,1,86.5,-4.0],["Q",68,-9,54,-9],["L",45,3],["Q",45,3,49.5,35.0],["Q",54,67,63.0,120.5],["Q",72,174,81.5,239.0],["Q",91,304,101.0,370.0],["Q",111,436,120.0,494.0],["Q",129,552,134.5,591.0],["Q",140,630,140,641],["Q",141,662,132.0,671.5],["Q",123,681,100,681],["L",62,681],["L",69,728],["Q",94,728,124.0,729.0],["Q",154,730,181.5,731.0],["Q",209,732,226.0,733.5],["Q",243,735,243,735],["L",254,721],["Q",254,721,247.0,692.5],["Q",240,664,229.5,614.0],["Q",219,564,206.0,499.5],["Q",193,435,180.0,364.0],["Q",167,293,157,222],["L",162,220],["Q",210,315,258.0,379.0],["Q",306,443,348,468],["Q",388,468,414.5,439.5],["Q",441,411,441,369],["Q",441,345,431.0,308.5],["Q",421,272,406.5,230.5],["Q",392,189,379.0,150.5],["Q",366,112,360,83],["Z"]]},"∂":{"adv":490,"cmds":[["M",332,435],["Q",306,521,246.5,583.5],["Q",187,646,101,693],["L",129,736],["L",141,741],["Q",233,699,305.0,633.0],["Q",377,567,419.0,481.5],["Q",461,396,461,293],["Q",461,227,441.5,171.5],["Q",422,116,387.0,74.5],["Q",352,33,305.5,10.5],["Q",259,-12,206,-12],["Q",146,-12,107.0,14.0],["Q",68,40,49.5,83.5],["Q",31,127,31,178],["Q",31,236,50.0,286.0],["Q",69,336,101.5,374.5],["Q",134,413,176.5,435.0],["Q",219,457,265,457],["Q",278,456,293.5,449.5],["Q",309,443,319.0,437.0],["Q",329,431,329,431],["Z"],["M",353,278],["Q",353,294,353.0,315.0],["Q",353,336,351,349],["Q",347,355,336.5,364.5],["Q",326,374,307.5,381.5],["Q",289,389,260,389],["Q",203,389,169.0,338.0],["Q",135,287,135,195],["Q",135,153,146.5,119.5],["Q",158,86,181.0,67.0],["Q",204,48,237,48],["Q",261,48,282.5,63.5],["Q",304,79,320.0,109.0],["Q",336,139,344.5,181.5],["Q",353,224,353,278],["Z"]]},"ψ":{"adv":548,"cmds":[["M",220,-12],["Q",127,-12,88.0,26.5],["Q",49,65,67,137],["L",105,281],["Q",118,331,93.5,346.0],["Q",69,361,17,334],["L",11,345],["Q",27,385,50.0,414.5],["Q",73,444,102,462],["Q",151,460,167.5,423.0],["Q",184,386,165,322],["L",133,219],["Q",116,160,146.0,127.0],["Q",176,94,247,94],["Q",306,94,348.0,119.0],["Q",390,144,416.0,194.0],["Q",442,244,452,320],["Q",443,359,434.0,391.5],["Q",425,424,413,455],["L",429,468],["Q",457,457,479.5,440.0],["Q",502,423,518,399],["Q",522,271,487.5,179.0],["Q",453,87,385.0,37.5],["Q",317,-12,220,-12],["Z"],["M",237,-241],["Q",216,-237,203.0,-233.0],["Q",190,-229,180,-223],["L",315,643],["L",324,654],["Q",339,652,352.5,647.5],["Q",366,643,380,636],["Q",366,570,350.5,487.0],["Q",335,404,320.0,311.0],["Q",305,218,290.5,123.0],["Q",276,28,264.5,-62.0],["Q",253,-152,245,-230],["Z"]]},"t":{"adv":294,"cmds":[["M",267,141],["L",280,111],["Q",252,77,222.5,49.0],["Q",193,21,168.5,4.5],["Q",144,-12,128,-12],["Q",90,-12,70.5,9.5],["Q",51,31,55,69],["L",108,393],["L",102,397],["L",36,400],["L",33,405],["L",38,441],["L",116,454],["Q",120,482,123.5,509.0],["Q",127,536,129.5,554.0],["Q",132,572,132,572],["L",238,607],["L",245,595],["Q",245,595,239.5,575.0],["Q",234,555,225.0,522.0],["Q",216,489,207,451],["L",324,452],["L",328,448],["L",319,401],["L",206,402],["L",195,396],["L",139,112],["Q",134,78,161,78],["Q",174,78,194.5,92.5],["Q",215,107,252,142],["Z"]]},"H":{"adv":722,"cmds":[["M",19,-11],["L",31,41],["Q",65,48,82.0,58.0],["Q",99,68,107.0,90.0],["Q",115,112,119,153],["L",166,535],["Q",170,568,164.0,578.5],["Q",158,589,137,589],["Q",132,589,123.0,588.5],["Q",114,588,106,587],["L",103,592],["L",116,641],["Q",142,641,174.0,639.5],["Q",206,638,226,638],["Q",244,638,275.5,641.0],["Q",307,644,346,647],["L",336,595],["Q",309,591,295.5,584.0],["Q",282,577,276.0,560.5],["Q",270,544,264,511],["L",231,306],["L",212,170],["Q",209,145,205.0,119.0],["Q",201,93,204,77],["Q",205,62,212.5,56.5],["Q",220,51,237,51],["Q",247,51,258.5,52.0],["Q",270,53,277,54],["Q",278,53,278.5,51.5],["Q",279,50,279,49],["L",264,-3],["Q",259,-2,242.0,-1.5],["Q",225,-1,204.5,-0.5],["Q",184,0,170,0],["Q",143,0,110.5,-1.5],["Q",78,-3,52.5,-5.5],["Q",27,-8,19,-11],["Z"],["M",211,284],["L",225,356],["Q",265,355,305.5,354.5],["Q",346,354,385,354],["Q",420,354,451.5,356.0],["Q",483,358,535,364],["L",525,295],["L",380,296],["Q",370,296,342.5,294.0],["Q",315,292,280.0,289.5],["Q",245,287,211,284],["Z"],["M",640,-3],["Q",617,-2,583.5,-1.0],["Q",550,0,521,0],["L",486,0],["Q",469,0,449.5,-0.5],["Q",430,-1,414.5,-1.5],["Q",399,-2,393,-2],["L",407,50],["Q",437,51,453.0,59.5],["Q",469,68,478.0,89.5],["Q",487,111,492,152],["L",539,535],["Q",543,567,537.5,578.0],["Q",532,589,511,589],["Q",505,589,495.5,588.5],["Q",486,588,479,587],["L",476,592],["L",490,641],["Q",490,641,498.5,641.0],["Q",507,641,520.5,640.5],["Q",534,640,549.0,639.5],["Q",564,639,577.5,638.5],["Q",591,638,599,638],["Q",622,638,654.5,641.0],["Q",687,644,721,647],["L",711,595],["Q",675,590,661.0,579.0],["Q",647,568,642,539],["Q",630,465,620.0,401.5],["Q",610,338,602.0,285.5],["Q",594,233,588.5,193.0],["Q",583,153,580.0,128.0],["Q",577,103,577,94],["Q",577,70,585.0,60.5],["Q",593,51,612,51],["Q",622,51,633.5,52.0],["Q",645,53,653,54],["Q",653,52,654.0,51.0],["Q",655,50,654,49],["Z"]]}}};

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
