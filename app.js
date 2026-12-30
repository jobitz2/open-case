import * as T from './vendor/three.js';
import { Session, clock, normalize } from './quiz.js';
import { DEVICES } from './devices.js';

const $ = (id) => document.getElementById(id);
const calm = matchMedia('(prefers-reduced-motion: reduce)');
const narrow = matchMedia('(max-width: 860px)');
const BLUE = 0x1f2de6, GREEN = 0x2c9a63, ORANGE = 0xe0702a, GROUND = 0xeef0f3, INK = 0x0b0c0e;

// ---------- data ----------
const deviceId = new URLSearchParams(location.search).get('device') === 'laptop' ? 'laptop' : 'desktop', device = DEVICES[deviceId];
const vec = (a) => new T.Vector3(...a);
document.title = device.title; $('find').placeholder = device.try; $('loading').textContent = `Loading the ${device.noun}…`;
$('credit').textContent = `${device.credit} Every part was modeled for this page and simplified.`;
$('view').setAttribute('aria-label', `${device.canvas} Drag to turn it, or use the arrow keys. Plus and minus zoom.`);
const loading = new T.GLTFLoader().setMeshoptDecoder(T.MeshoptDecoder).loadAsync(device.model); loading.catch(() => {});   // handled where it is awaited
const data = await fetch(device.data).then((r) => r.json());
const parts = data.parts, byId = new Map(parts.map((p) => [p.id, p])), systemName = new Map(data.systems.map((s) => [s.id, s.name]));
$('lead').textContent = device.lead(parts.length);
const state = { mode: 'explore', system: '', picked: null, body: 'xray', session: null, scope: 'common', results: null };
const store = { get(k) { try { return JSON.parse(localStorage.getItem(device.save + k)); } catch { return null; } }, set(k, v) { try { localStorage.setItem(device.save + k, JSON.stringify(v)); } catch { /* private window: scores just aren't kept */ } } };

// ---------- scene ----------
const canvas = $('view');
let renderer;
try { renderer = new T.WebGLRenderer({ canvas, antialias: true }); }
catch { $('loading').textContent = 'This browser can’t draw 3D right now. Try turning on hardware acceleration, or use another browser.'; throw new Error('WebGL unavailable'); }
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.toneMapping = T.NeutralToneMapping; renderer.toneMappingExposure = 1.15;
const scene = new T.Scene(); renderer.setClearColor(GROUND, 1); renderer.autoClear = false;
const pm = new T.PMREMGenerator(renderer); scene.environment = pm.fromScene(new T.RoomEnvironment(), .04).texture; scene.environmentIntensity = .85;
const sun = new T.DirectionalLight(0xffffff, 1.6); sun.position.set(3, 6, 4); sun.layers.enableAll(); scene.add(sun);
const camera = new T.PerspectiveCamera(32, 1, .02, 60); camera.position.set(6, 3, 7);
const orbit = new T.OrbitControls(camera, canvas);
Object.assign(orbit, { enableDamping: !calm.matches, dampingFactor: .09, minDistance: .25, maxDistance: 34, enablePan: true, zoomToCursor: false });
{ // soft shadow on the ground
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'), r = g.createRadialGradient(64, 64, 4, 64, 64, 64);
  r.addColorStop(0, 'rgba(11,12,14,.38)'); r.addColorStop(.6, 'rgba(11,12,14,.14)'); r.addColorStop(1, 'rgba(11,12,14,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  const m = new T.Mesh(new T.CircleGeometry(1, 48), new T.MeshBasicMaterial({ map: new T.CanvasTexture(c), transparent: true, depthWrite: false })); m.rotation.x = -Math.PI / 2; m.scale.set(...device.shadow, 1); m.position.y = -.005; m.renderOrder = -1; scene.add(m);
}
const flat = (color, opacity) => new T.MeshStandardMaterial({ color, roughness: .5, metalness: 0, side: opacity ? T.FrontSide : T.DoubleSide, ...(opacity ? { transparent: true, opacity, depthWrite: false } : {}) });
const CLAY = 0xc3cad4;   // the parts you are not being asked about
const LOOK = { ghost: flat(CLAY, .5), dim: flat(CLAY, .5), hot: flat(BLUE), right: flat(GREEN), missed: flat(ORANGE), shell: flat(INK, .045), rightCover: flat(GREEN, .14), missedCover: flat(ORANGE, .2) };
LOOK.hot.emissive = new T.Color(BLUE); LOOK.hot.emissiveIntensity = .25;

const pieces = [];   // { id, node, meshes, home, ex, center, radius, side, cover }
let dirty = true, apart = 0, apartGoal = 0, flight = null;
const wake = () => { dirty = true; };

// ---------- drawing ----------
// Drawn in three steps: depth of the clay parts (so only their nearest surface shows), then clay and panels, then the parts in focus on top.
// The part being asked about also gets a thin dark edge, so small or pale ones can still be found.
const BACK = 1, FRONT = 2, depthOnly = new T.MeshBasicMaterial({ colorWrite: false });
const edge = new T.MeshBasicMaterial({ color: INK, side: T.DoubleSide, depthTest: false, depthWrite: false }), edgeSize = { value: new T.Vector2() };
edge.onBeforeCompile = (s) => {
  s.uniforms.edgeSize = edgeSize;
  s.vertexShader = 'uniform vec2 edgeSize;\n' + s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n  gl_Position.xy += normalize(normalMatrix * normal).xy * edgeSize * gl_Position.w;');
};
function draw() {
  renderer.clear();
  camera.layers.set(BACK); scene.overrideMaterial = depthOnly; renderer.render(scene, camera); scene.overrideMaterial = null;
  camera.layers.enable(0); renderer.render(scene, camera);
  camera.layers.set(FRONT);
  if (state.session) { edgeSize.value.set(3 / innerWidth, 3 / innerHeight); scene.overrideMaterial = edge; renderer.render(scene, camera); scene.overrideMaterial = null; }
  renderer.clearDepth(); renderer.render(scene, camera);
}
const seeThrough = new Map();   // glass is nearly invisible on its own, so the asked-for copy is less clear
function real(own) {
  if (!own.transparent) return own;
  if (!seeThrough.has(own)) { const m = own.clone(); m.opacity = .5; seeThrough.set(own, m); }
  return seeThrough.get(own);
}
function paint(mesh, look) { mesh.material = look === 'real' ? real(mesh.userData.own) : look ? LOOK[look] : mesh.userData.own; mesh.layers.set(look === 'ghost' || look === 'dim' ? BACK : look === 'shell' || look?.endsWith('Cover') ? 0 : FRONT); }
function lookOf(id) {
  const s = state.session;
  if (s) return id === s.current?.id ? 'real' : 'ghost';
  if (state.results) return state.results.get(id) ?? 'ghost';
  if (state.picked) return id === state.picked ? 'hot' : 'dim';
  return state.system && byId.get(id).system !== state.system ? 'ghost' : null;
}
function repaint() {
  for (const p of pieces) {
    let l = lookOf(p.id); p.node.visible = true;
    if (p.cover && l !== 'hot' && l !== 'real') {   // panels follow the case buttons, so they never hide what is inside
      if (state.results) { if (l !== 'ghost') l += 'Cover'; }
      else if (state.session) l = 'shell';
      else if (state.system !== byId.get(p.id).system) {
        p.node.visible = state.body !== 'off';
        if (state.body === 'xray') l = 'shell';
      }
    }
    p.look = l; for (const m of p.meshes) paint(m, l);
  }
  wake();
}
function place() { for (const p of pieces) p.node.position.copy(p.home).addScaledVector(p.ex, apart); }

/** Free area of the canvas once the panels are taken away, as fractions; keeps the PC centered in it. */
function offsetView() {
  const w = innerWidth, h = innerHeight; let l = 0, r = 0, t = 60, b = 90;
  if (!narrow.matches) {
    if (state.mode === 'explore') { l = $('panel').offsetWidth; r = $('card').hidden ? 0 : $('card').offsetWidth + 24; }
    else if (!$('setup').hidden || !$('result').hidden) l = 404;
    else if (!$('quiz').hidden) t = 84 + $('quiz').offsetHeight;
  } else {
    b = $('stage').offsetHeight - document.querySelector('.tools').offsetTop + 8;
    if (!$('quiz').hidden) t = 70 + $('quiz').offsetHeight;
    else if (!$('setup').hidden) t = Math.min(h * .55, 70 + $('setup').offsetHeight);
    if (!$('card').hidden) b += 8 + $('card').offsetHeight;
    if (!$('result').hidden) b += 8 + $('result').offsetHeight;
  }
  const fw = Math.max(120, w - l - r), fh = Math.max(120, h - t - b);
  camera.setViewOffset(w, h, w / 2 - (l + fw / 2), h / 2 - (t + fh / 2), w, h);
  return { fw, fh, w, h };
}
function fly(target, dir, radius, quick, across = radius) {
  const f = offsetView(), half = Math.tan((camera.fov * Math.PI) / 360);
  const dist = Math.min(orbit.maxDistance, Math.max(radius / f.fh, across / f.fw) * f.h / half);
  const to = target.clone().addScaledVector(dir.clone().normalize(), dist);
  if (quick || calm.matches) { camera.position.copy(to); orbit.target.copy(target); flight = null; orbit.update(); wake(); return; }
  flight = { t: 0, p0: camera.position.clone(), p1: to, q0: orbit.target.clone(), q1: target.clone() }; wake();
}
const home = (quick) => { const h = device.home, a = device.apart; fly(vec(h.at).addScaledVector(vec(a.at), apartGoal), vec(h.from), h.tall + a.tall * apartGoal, quick, h.wide + a.wide * apartGoal); };
/** Look at one part from its open side, with enough around it to see where it sits. */
function focus(id) {
  const set = pieces.filter((p) => p.id === id); if (!set.length) return;
  const ball = new T.Sphere().makeEmpty();
  for (const p of set) ball.union(new T.Sphere(p.center.clone().addScaledVector(p.ex, apartGoal), p.radius));
  const view = device.byPart[id] ?? device.bySystem[byId.get(id).system] ?? device.usual;
  fly(ball.center, vec(device.views[view]), Math.max(ball.radius * (ball.radius > 1.2 ? 1.25 : 1.9), .5));
}
const clockTick = { last: performance.now() };
renderer.setAnimationLoop((now) => {
  const dt = Math.min(.05, (now - clockTick.last) / 1000); clockTick.last = now;
  if (Math.abs(apartGoal - apart) > .0005) { apart = calm.matches ? apartGoal : apart + (apartGoal - apart) * Math.min(1, dt * 9); if (Math.abs(apartGoal - apart) <= .0005) apart = apartGoal; place(); wake(); }
  if (flight) {
    flight.t = Math.min(1, flight.t + dt / .75); const e = 1 - (1 - flight.t) ** 3;
    camera.position.lerpVectors(flight.p0, flight.p1, e); orbit.target.lerpVectors(flight.q0, flight.q1, e); if (flight.t === 1) flight = null; wake();
  }
  if (orbit.update()) dirty = true;
  if (dirty) { dirty = false; draw(); }
});
orbit.addEventListener('start', () => { flight = null; });
new ResizeObserver(() => {
  const w = innerWidth, h = innerHeight; renderer.setSize(w, h, false); camera.aspect = w / h; offsetView(); camera.updateProjectionMatrix(); wake();
}).observe(document.documentElement);

// ---------- picking ----------
const ray = new T.Raycaster(); ray.layers.enableAll(); const at = new T.Vector2();
function pieceAt(x, y) {
  at.set((x / innerWidth) * 2 - 1, 1 - (y / innerHeight) * 2); ray.setFromCamera(at, camera);
  const list = pieces.filter((p) => p.node.visible && p.look !== 'ghost' && p.look !== 'shell').flatMap((p) => p.meshes);
  const hits = ray.intersectObjects(list, false).map((h) => h.object.userData.piece);
  return hits.find((p) => !(p.id === 'glass_panel' || (p.cover && state.results))) ?? hits[0] ?? null;   // you can click through glass
}
let down = null, moveQueued = false;
canvas.addEventListener('pointerdown', (e) => { down = { x: e.clientX, y: e.clientY }; });
canvas.addEventListener('pointerup', (e) => {
  if (!down || Math.hypot(e.clientX - down.x, e.clientY - down.y) > 6) { down = null; return; }
  down = null; if (state.session || state.mode !== 'explore' && !state.results) return;
  const p = pieceAt(e.clientX, e.clientY);
  if (state.results) { showTag(p, e.clientX, e.clientY); return; }
  if (p) pick(p.id, false); else if (state.picked) pick(null);
});
canvas.addEventListener('pointermove', (e) => {
  if (e.pointerType !== 'mouse' || e.buttons || moveQueued) return; moveQueued = true;
  requestAnimationFrame(() => { moveQueued = false; if (state.session || state.mode !== 'explore' && !state.results) return showTag(null); showTag(pieceAt(e.clientX, e.clientY), e.clientX, e.clientY); });
});
canvas.addEventListener('pointerleave', () => showTag(null));
function showTag(p, x, y) {
  const t = $('tag'); t.hidden = !p; canvas.style.cursor = p ? 'pointer' : ''; if (!p) return;
  t.textContent = byId.get(p.id).name; t.style.transform = `translate(${Math.max(4, Math.min(x + 14, innerWidth - t.offsetWidth - 8))}px, ${Math.max(4, y - 38)}px)`;
}
canvas.addEventListener('keydown', (e) => {
  const turn = { ArrowLeft: [-.15, 0], ArrowRight: [.15, 0], ArrowUp: [0, -.12], ArrowDown: [0, .12] }[e.key], zoom = { '+': .87, '=': .87, '-': 1.15 }[e.key];
  if (!turn && !zoom) return; e.preventDefault(); flight = null;
  const o = camera.position.clone().sub(orbit.target), r = o.length() * (zoom ?? 1); let th = Math.atan2(o.x, o.z), ph = Math.acos(o.y / o.length());
  if (turn) { th += turn[0]; ph = Math.min(3, Math.max(.1, ph + turn[1])); }
  camera.position.copy(orbit.target).add(new T.Vector3(Math.sin(ph) * Math.sin(th), Math.cos(ph), Math.sin(ph) * Math.cos(th)).multiplyScalar(r)); wake();
});

// ---------- explore ----------
function drawList() {
  const q = normalize($('find').value), box = $('list'); box.replaceChildren(); let n = 0;
  for (const s of data.systems) {
    if (state.system && s.id !== state.system) continue;
    const hits = parts.filter((p) => p.system === s.id && (!q || [p.name, ...p.also].some((x) => normalize(x).includes(q)))); if (!hits.length) continue;
    const h = document.createElement('h2'); h.textContent = s.name; box.append(h);
    for (const p of hits) { n++; const b = document.createElement('button'); b.type = 'button'; b.textContent = p.name; b.dataset.id = p.id; if (p.id === state.picked) b.setAttribute('aria-current', 'true'); box.append(b); }
  }
  if (!n) { const p = document.createElement('p'); p.textContent = 'No part matches. Try a shorter word, or choose all systems.'; box.append(p); }
}
function pick(id, fromList = true) {
  state.picked = id; const p = id && byId.get(id); $('card').hidden = !p;
  if (p) {
    $('cardSystem').textContent = systemName.get(p.system); $('cardName').textContent = p.name; $('cardDoes').textContent = p.does; $('cardFails').textContent = p.fails;
    const also = p.also.filter((n, i, l) => normalize(n) !== normalize(p.name) && l.findIndex((m) => normalize(m) === normalize(n)) === i).slice(0, 2);
    $('cardAlso').textContent = `Also called ${also.join(' or ')}`; $('cardAlso').hidden = !also.length;
    if (state.body === 'solid') setBody('xray');
  }
  for (const b of $('list').querySelectorAll('button')) { const on = b.dataset.id === id; b.toggleAttribute('aria-current', on); if (on) { b.setAttribute('aria-current', 'true'); if (!fromList) b.scrollIntoView({ block: 'nearest' }); } }
  repaint(); if (p) focus(id); else { offsetView(); wake(); } remember();
}
$('list').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) { listOpen(false); pick(b.dataset.id); } });
$('find').addEventListener('input', drawList);
$('systemPick').addEventListener('change', (e) => { setSystem(e.target.value); });
function setSystem(id) { state.system = id; $('systemPick').value = id; if (state.picked && id && byId.get(state.picked).system !== id) pick(null); drawList(); repaint(); remember(); }
$('cardClose').addEventListener('click', () => { pick(null); (narrow.matches ? $('openList') : $('find')).focus(); });
function listOpen(on) { document.body.classList.toggle('list-open', on); $('openList').setAttribute('aria-expanded', on); $('openList').textContent = on ? 'Close list' : 'Parts list'; }
$('openList').addEventListener('click', () => { const on = !document.body.classList.contains('list-open'); listOpen(on); if (on) $('panel').focus(); });

// ---------- view tools ----------
function setBody(v) { state.body = v; for (const b of document.querySelectorAll('[data-body]')) b.setAttribute('aria-pressed', b.dataset.body === v); repaint(); }
for (const b of document.querySelectorAll('[data-body]')) b.addEventListener('click', () => setBody(b.dataset.body));
function setApart(v) { apartGoal = v; $('apart').value = v * 100; wake(); }
$('apart').addEventListener('input', (e) => setApart(e.target.value / 100));
$('apart').addEventListener('change', () => { const id = state.session?.current.id ?? state.picked; if (id) focus(id); else home(); });
$('resetView').addEventListener('click', () => { setApart(0); if (state.session) focus(state.session.current.id); else { if (state.picked) pick(null); home(); } });

// ---------- rounds ----------
const COMMON = parts.filter((p) => p.core);
const scopeParts = (s) => (s === 'common' ? COMMON : s === 'all' ? parts : parts.filter((p) => p.system === s));
const scopeName = (s) => (s === 'common' ? 'Common parts' : s === 'all' ? device.whole : s === 'misses' ? 'Your misses' : systemName.get(s));
function drawSetup() {
  const test = state.mode === 'test'; $('setupTitle').textContent = test ? 'Name them all' : 'Learn them first';
  $('setupText').textContent = test ? 'One part at a time, one try each, no hints. The clock starts when you do.' : 'Miss a part and you get a hint and a second try. Misses come back a few questions later.';
  const box = $('scopeChoices'); box.replaceChildren();
  for (const s of ['common', 'all', ...data.systems.map((x) => x.id)]) {
    const l = document.createElement('label'), i = document.createElement('input'), t = document.createElement('span'); i.type = 'radio'; i.name = 'scope'; i.value = s; i.checked = s === state.scope; t.textContent = `${scopeName(s)} (${scopeParts(s).length})`; l.append(i, t); box.append(l);
  }
  $('startBtn').textContent = test ? 'Start the test' : 'Start practice'; bestLine();
}
function bestLine() { const b = state.mode === 'test' && store.get('best:' + state.scope); $('bestLine').hidden = !b; if (b) $('bestLine').textContent = `Your best: ${b.right} of ${b.total} in ${clock(b.seconds)}`; }
$('scopeChoices').addEventListener('change', (e) => { state.scope = e.target.value; bestLine(); remember(); });
$('setupForm').addEventListener('submit', (e) => { e.preventDefault(); start(scopeParts(state.scope), state.scope); });

let ticker = 0;
function start(list, scope) {
  state.session = new Session({ parts: list, all: parts, mode: state.mode }); state.roundScope = scope; state.results = null; state.picked = null;
  show('quiz'); setApart(0); clearInterval(ticker); ticker = setInterval(tick, 500); question();
}
function tick() { const s = state.session; if (s) $('quizClock').textContent = clock(s.seconds); }
function say(text, kind = '') { const f = $('feedback'); f.replaceChildren(...[].concat(text)); f.dataset.kind = kind; }
function strong(t) { const s = document.createElement('strong'); s.textContent = t; return s; }
function question() {
  const s = state.session; $('answer').value = ''; $('answer').readOnly = false; $('checkBtn').textContent = 'Check'; $('skipBtn').hidden = false; say('');
  $('ask').textContent = isPlural(s.current) ? 'What are these parts?' : 'What is this part?'; count(); tick(); repaint(); focus(s.current.id);
  $('answer').focus({ preventScroll: true });
}
const isPlural = (p) => /[^s]s$/.test(p.name);
const inText = (n) => n.replace(/^(?!Wi-|Ethernet)[A-Z](?=[a-z]+\b)/, (c) => c.toLowerCase());
function count() { const s = state.session; $('quizCount').textContent = s.mode === 'test' ? `${s.answered} of ${s.total} answered, ${s.right} right` : `${s.answered} of ${s.total} learned`; $('quizBar').value = s.answered / s.total; }
function react(r) {
  if (!r) return;
  if (!r.closed) { if (r.verdict === 'partial') say('Close. Be more specific.', ''); else { say(`Not that one. ${r.hint}.`, 'wrong'); $('answer').select(); } return; }
  count(); $('answer').readOnly = true; $('skipBtn').hidden = true; $('checkBtn').textContent = state.session.queue.length === 1 && !state.session.again ? 'See results' : 'Next';
  if (r.ok) say(r.verdict === 'typo' ? ['Right. It’s spelled ', strong(r.part.name), '.'] : state.session.mode === 'practice' ? ['Right. ', r.part.does] : 'Right.', 'right');
  else say([isPlural(r.part) ? 'These are the ' : 'This is the ', strong(inText(r.part.name)), '. ', state.session.mode === 'practice' ? r.part.does : ''], 'wrong');
  if (r.ok && r.verdict === 'right' && state.session.mode === 'test') { const at = state.session; setTimeout(() => { if (state.session === at && !at.open) advance(); }, 450); }
}
function advance() { const s = state.session; if (!s || s.open) return; s.next(); if (s.finished) finish(); else question(); }
$('answerForm').addEventListener('submit', (e) => { e.preventDefault(); const s = state.session; if (!s) return; if (!s.open) return advance(); if (!$('answer').value.trim()) { say('Type a name, or skip it.'); return $('answer').focus(); } react(s.submit($('answer').value)); });
$('skipBtn').addEventListener('click', () => { react(state.session?.skip()); $('answer').focus(); });
$('quitBtn').addEventListener('click', () => { const s = state.session; if (s.results.size) { s.ended ??= s.now(); finish(true); } else go(state.mode); });

function finish(early = false) {
  const s = state.session; clearInterval(ticker); state.results = new Map(s.results); state.session = null; state.lastMisses = s.missed; state.lastTotal = s.total;
  $('resultScope').textContent = `${s.mode === 'test' ? 'Test' : 'Practice'}: ${inText(scopeName(state.roundScope))}${early ? ', ended early' : ''}`;
  $('resultTitle').textContent = `${s.right} of ${s.total}`;
  $('resultStats').replaceChildren(...[['Time', clock(s.seconds)], ['Accuracy', `${s.accuracy}%`], ['Best streak', s.bestStreak]].map(([k, v]) => { const d = document.createElement('div'), a = document.createElement('dt'), b = document.createElement('dd'); a.textContent = k; b.textContent = v; d.append(a, b); return d; }));
  let note = s.missed.length ? `Missed: ${s.missed.slice(0, 4).map((id) => inText(byId.get(id).name)).join(', ')}${s.missed.length > 4 ? ` and ${s.missed.length - 4} more` : ''}.` : early ? 'No misses so far.' : 'You named every part.';
  if (s.mode === 'test' && !early && state.roundScope !== 'misses') {
    const key = 'best:' + state.roundScope, b = store.get(key);
    if (!b || s.right > b.right || (s.right === b.right && s.seconds < b.seconds)) { store.set(key, { right: s.right, total: s.total, seconds: s.seconds }); if (b) note += ' That’s your new best.'; }
  }
  $('resultNote').textContent = note; $('againMisses').hidden = !s.missed.length; $('again').classList.toggle('primary', !s.missed.length);
  show('result'); repaint(); home(); $('result').focus({ preventScroll: true });
}
$('again').addEventListener('click', () => start(state.roundScope === 'misses' ? state.lastMisses.length ? state.lastMisses.map((i) => byId.get(i)) : scopeParts(state.scope) : scopeParts(state.roundScope), state.roundScope === 'misses' && !state.lastMisses.length ? state.scope : state.roundScope));
$('againMisses').addEventListener('click', () => { const m = state.lastMisses.map((i) => byId.get(i)); setMode('practice'); start(m, 'misses'); });

// ---------- modes ----------
function show(name) { for (const id of ['setup', 'quiz', 'result']) $(id).hidden = id !== name; if (name) $('card').hidden = true; showTag(null); }
function setMode(m) { state.mode = m; document.body.dataset.mode = m; for (const b of document.querySelectorAll('[data-go]')) b.setAttribute('aria-pressed', b.dataset.go === m); }
function go(m) {
  clearInterval(ticker); state.session = null; state.results = null; state.picked = null; setMode(m); listOpen(false); setApart(0);
  if (m === 'explore') show(null); else { show('setup'); drawSetup(); }
  repaint(); home(); remember();
}
for (const b of document.querySelectorAll('[data-go]')) b.addEventListener('click', () => go(b.dataset.go));
function remember() {
  const q = new URLSearchParams(); if (state.mode !== 'explore') { q.set('mode', state.mode); q.set('parts', state.scope); } else { if (state.system) q.set('system', state.system); if (state.picked) q.set('part', state.picked); }
  for (const a of document.querySelectorAll('[data-device]')) {
    const to = new URLSearchParams(); if (a.dataset.device === 'laptop') to.set('device', 'laptop'); if (state.mode !== 'explore') to.set('mode', state.mode);
    a.href = to.size ? '?' + to : './';
  }
  if (deviceId === 'laptop') q.set('device', 'laptop');
  history.replaceState(null, '', q.size ? '?' + q : location.pathname);
}

// ---------- start ----------
$('systemPick').append(new Option('All systems', ''), ...data.systems.map((s) => new Option(s.name, s.id)));
drawList();
try {
  const gltf = await loading;
  scene.add(gltf.scene); gltf.scene.updateMatrixWorld(true);
  gltf.scene.traverse((o) => {
    const { id, ex, side, cover } = o.userData; if (!id) return;
    const meshes = []; o.traverse((m) => { if (m.isMesh) { m.userData.own = m.material; meshes.push(m); } });
    const ball = new T.Box3().setFromObject(o, true).getBoundingSphere(new T.Sphere());
    const p = { id, side: side || '', cover: !!cover, node: o, meshes, home: o.position.clone(), ex: new T.Vector3(...ex), center: ball.center, radius: ball.radius }; for (const m of meshes) m.userData.piece = p; pieces.push(p);
  });
} catch (err) { $('loading').textContent = `The ${device.noun} didn’t load. Check your connection and reload the page.`; throw err; }
$('loading').remove(); canvas.classList.add('ready');
const q = new URLSearchParams(location.search), mode = q.get('mode');
if (q.get('parts') && scopeParts(q.get('parts')).length) state.scope = q.get('parts');
if (mode === 'practice' || mode === 'test') { go(mode); home(true); }
else if (byId.has(q.get('part'))) { home(true); pick(q.get('part')); }
else {   // the entrance: the closed case, then the case fades to show what is inside
  if (systemName.has(q.get('system'))) setSystem(q.get('system'));
  if (calm.matches || state.system) { repaint(); home(true); }
  else { setBody('solid'); fly(vec(device.home.at), vec(device.closed.from), device.closed.tall, true, device.closed.wide); setTimeout(() => { if (state.mode === 'explore' && state.body === 'solid') { setBody('xray'); if (!state.picked) home(); } }, 1300); }
}
for (const a of document.querySelectorAll('[data-device]')) if (a.dataset.device === deviceId) a.setAttribute('aria-current', 'page');
remember();
window.opencase = { state, pieces, ready: true };
