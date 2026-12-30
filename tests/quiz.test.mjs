import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { check, normalize, distance, Session, hint, clock } from '../quiz.js';
const read = (f) => readFileSync(new URL(f, import.meta.url));
const load = (name) => JSON.parse(read(`../${name}.json`));
const { parts } = load('desktop'), laptop = load('laptop').parts;
const lists = { desktop: parts, laptop };
const every = (name, fn) => { for (const [device, list] of Object.entries(lists)) test(`${device}: ${name}`, () => fn(list)); };
const say = (typed, part, all, want) => assert.equal(check(typed, part, all), want, `${typed} -> ${part.id}`);
const by = (id) => parts.find((p) => p.id === id);
const is = (typed, id, want) => assert.equal(check(typed, by(id), parts), want, `${typed} -> ${id}`);

every('every name and other name is accepted, in any case', (parts) => {
  for (const p of parts) for (const n of [p.name, ...p.also]) { say(n, p, parts, 'right'); say(`  ${n.toUpperCase()}! `, p, parts, 'right'); }
});
every('no name answers two parts', (parts) => {
  const seen = new Map();
  for (const p of parts) for (const n of new Set([p.name, ...p.also].map(normalize))) { assert.ok(!seen.has(n), `"${n}" is both ${seen.get(n)} and ${p.id}`); seen.set(n, p.id); }
});
every('no part accepts the name of another part, except words both share', (parts) => {
  for (const p of parts) for (const q of parts) if (p !== q) for (const n of [q.name, ...q.also]) { if ((p.shares ?? []).map(normalize).includes(normalize(n))) continue; const v = check(n, p, parts); assert.ok(v === 'wrong', `${n} -> ${p.id} gave ${v}`); }
});
test('shared words are accepted by every part that lists them', () => {
  for (const p of parts) for (const n of p.shares ?? []) is(n, p.id, 'right');
  is('gpu', 'gpu_chip', 'right'); is('gpu', 'graphics_card', 'right'); is('ssd', 'nvme_ssd', 'right'); is('ssd', 'sata_ssd', 'right'); is('usb port', 'usb_c_port', 'right');
});
test('small typos pass, near-miss names do not', () => {
  is('mothrboard', 'motherboard', 'typo'); is('thermal past', 'thermal_paste', 'typo'); is('procesor', 'cpu', 'typo'); is('mother board', 'motherboard', 'right'); is('grafics card', 'graphics_card', 'typo');
  is('usb c port', 'usb_a_ports', 'wrong'); is('usb a port', 'usb_c_port', 'wrong'); is('cpu fan', 'gpu_fans', 'wrong'); is('gpu power cable', 'cpu_power_cable', 'wrong'); is('sata data cable', 'sata_power_cable', 'wrong');
  is('pcie x1 slot', 'pcie_x16_slot', 'wrong'); is('banana', 'ram', 'wrong'); is('', 'ram', 'wrong'); is('rim', 'ram', 'wrong'); is('sata ssd', 'nvme_ssd', 'wrong');
});
test('spelling variants and plurals', () => { is('hard disc', 'hard_drive', 'right'); is('USB-A', 'usb_a_ports', 'right'); is('m2 slot', 'm2_slot', 'right'); is('the processor', 'cpu', 'right'); is('a motherboard', 'motherboard', 'right'); is('heat pipe', 'heat_pipes', 'right'); is('PC case', 'case_frame', 'right'); is('IO shield', 'io_shield', 'right'); is('wifi antenna', 'wifi_antennas', 'right'); });
test('a true but vague answer is partial', () => { is('fan', 'cpu_fan', 'partial'); is('slot', 'm2_slot', 'partial'); is('power cable', 'atx_cable', 'partial'); is('ports', 'sata_ports', 'partial'); });
test('laptop answers', () => {
  const on = (typed, id, want) => say(typed, laptop.find((p) => p.id === id), laptop, want);
  on('touchpad', 'trackpad', 'right'); on('sodimm', 'ram', 'right'); on('back light', 'keyboard_backlight', 'right'); on('back light', 'backlight', 'right'); on('usb port', 'usb_c_ports', 'right'); on('io board', 'io_board', 'right');
  on('hinge', 'hinges', 'right'); on('trakpad', 'trackpad', 'typo'); on('battery', 'cmos_battery', 'wrong'); on('usb a ports', 'usb_c_ports', 'wrong'); on('keyboard', 'keyboard_backlight', 'wrong'); on('port', 'hdmi_port', 'partial');
});
test('distance', () => { assert.equal(distance('ab', 'ba'), 1); assert.equal(distance('kitten', 'sitting'), 3); });

const run = (mode, n = 6) => { let t = 0; return new Session({ parts: parts.slice(0, n), all: parts, mode, random: () => 0.4, now: () => (t += 1000) }); };
test('test mode: one try each, scores and misses', () => {
  const s = run('test'); let i = 0; const wrong = [];
  while (!s.finished) { const p = s.current; if (i++ === 2) { wrong.push(p.id); assert.equal(s.submit('banana').closed, true); } else assert.equal(s.submit(p.name).ok, true); assert.equal(s.submit(p.name), null); s.next(); }
  assert.equal(s.right, 5); assert.deepEqual(s.missed, wrong); assert.equal(s.accuracy, 83); assert.equal(s.bestStreak, 3); assert.equal(s.results.size, 6); assert.ok(s.ended);
});
test('practice mode: hint first, then the miss comes back until it is right', () => {
  const s = run('practice'); const first = s.current;
  const a = s.submit('banana'); assert.equal(a.closed, false); assert.match(a.hint, /Starts with/);
  assert.equal(s.submit('banana').closed, true); s.next(); assert.equal(s.queue[3].id, first.id);
  let n = 0; while (!s.finished && n++ < 50) { s.submit(s.current.name); s.next(); }
  assert.equal(n, 6); assert.deepEqual(s.missed, [first.id]); assert.equal(s.answered, 6);
});
test('skip counts as a miss', () => { const s = run('test'); const id = s.current.id; s.skip(); assert.deepEqual(s.missed, [id]); });
test('helpers', () => { assert.equal(clock(125), '2:05'); assert.match(hint(by('pcie_x16_slot')), /^Starts with P, 3 words, 4 \+ 3 \+ 4 characters$/); });

for (const [name, file] of [['desktop', 'pc'], ['laptop', 'laptop']]) test(`${name}.json and ${file}.glb list the same parts`, () => {
  const { parts, systems } = load(name), b = read(`../model/${file}.glb`), g = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)).toString());
  const inModel = new Map(g.nodes.filter((n) => n.extras?.id).map((n) => [n.extras.id, n.extras.system]));
  assert.deepEqual([...inModel.keys()].sort(), parts.map((p) => p.id).sort());
  for (const p of parts) assert.equal(inModel.get(p.id), p.system, p.id);
  assert.ok(systems.every((s) => parts.some((p) => p.system === s.id)));
});
