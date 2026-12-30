// Answer checking and quiz sessions. No page code in here, so tests can import it on its own.

const SPELLING = { disk: 'disc', disks: 'discs', aluminium: 'aluminum', colour: 'color', grey: 'gray' };
const FILLER = new Set(['the', 'a', 'an', 'my', 'pc', 'computer']);

export function normalize(text) {
  const words = String(text).normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase()
    .replace(/['’]/g, '').replace(/&/g, ' and ').replace(/[^a-z0-9]+/g, ' ').trim().split(' ')
    .filter(Boolean).map((w) => SPELLING[w] ?? w);
  const kept = words.filter((w, i) => !FILLER.has(w) || (w === 'a' && i > 0))   // keep the A in USB-A;
  return (kept.length ? kept : words).map(singular).join(' ');
}
function singular(w) {
  if (w.length < 4 || /(ss|us|is)$/.test(w)) return w;
  return w.endsWith('s') ? w.slice(0, -1) : w;
}

// Edits needed to turn a into b; swapping two neighbouring letters counts as one.
export function distance(a, b) {
  const d = Array.from({ length: a.length + 1 }, (_, i) => [i, ...Array(b.length).fill(0)]);
  for (let j = 0; j <= b.length; j++) d[0][j] = j;
  for (let i = 1; i <= a.length; i++) for (let j = 1; j <= b.length; j++) {
    const same = a[i - 1] === b[j - 1] ? 0 : 1;
    d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + same);
    if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) d[i][j] = Math.min(d[i][j], d[i - 2][j - 2] + 1);
  }
  return d[a.length][b.length];
}
const slack = (n) => (n >= 11 ? 2 : n >= 5 ? 1 : 0);
const squash = (s) => s.replace(/ /g, '');
const cache = new WeakMap();
// `shares` holds words that are true for more than one part, such as "GPU" for the card and for its chip.
const labels = (part) => {
  if (!cache.has(part)) cache.set(part, [part.name, ...part.also, ...(part.shares ?? [])].map(normalize));
  return cache.get(part);
};

/** 'right' | 'typo' (accepted, but misspelled) | 'partial' (true but too vague) | 'wrong' */
export function check(typed, part, all) {
  const t = normalize(typed);
  if (!t) return 'wrong';
  const mine = labels(part);
  if (mine.some((l) => l === t || squash(l) === squash(t))) return 'right';
  const others = all.filter((p) => p.id !== part.id).flatMap(labels);
  if (others.some((l) => l === t || squash(l) === squash(t))) return 'wrong';     // it names a different part
  const s = squash(t);
  const near = (list) => Math.min(...list.map((l) => {
    const q = squash(l), room = slack(q.length);
    if (Math.abs(q.length - s.length) > room) return 99;
    const d = distance(s, q);
    return d <= room ? d : 99;
  }));
  const m = near(mine);
  if (m < 99 && m < near(others)) return 'typo';
  const main = normalize(part.name).split(' '), words = t.split(' ');
  if (main.length > 1 && words.length < main.length && words.every((w) => main.includes(w))) return 'partial';
  return 'wrong';
}

export const hint = (part) => {
  const words = part.name.split(/[\s-]+/);
  return `Starts with ${words[0][0].toUpperCase()}, ${words.length === 1 ? '1 word' : `${words.length} words`}, ${words.map((w) => w.replace(/[^a-z0-9]/gi, '').length).join(' + ')} characters`;
};

export function shuffle(list, random = Math.random) {
  const a = [...list];
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}

/** One round. mode 'test': one try each. mode 'practice': a second try with a hint, and misses come back. */
export class Session {
  constructor({ parts, all, mode, random = Math.random, now = () => Date.now() }) {
    Object.assign(this, { all, mode, now, total: parts.length });
    this.queue = shuffle(parts, random);
    this.results = new Map();       // id -> 'right' | 'missed', from the first time the part is asked
    this.tries = 0; this.streak = 0; this.bestStreak = 0; this.open = true; this.done = new Set();
    this.started = now(); this.ended = null;
  }
  get current() { return this.queue[0] ?? null; }
  get finished() { return this.queue.length === 0; }
  get right() { return [...this.results.values()].filter((r) => r === 'right').length; }
  get missed() { return [...this.results].filter(([, r]) => r === 'missed').map(([id]) => id); }
  get answered() { return this.mode === 'practice' ? this.done.size : this.results.size; }
  get accuracy() { return this.results.size ? Math.round((100 * this.right) / this.results.size) : 0; }
  get seconds() { return Math.round(((this.ended ?? this.now()) - this.started) / 1000); }

  submit(text) {
    if (!this.open || !this.current) return null;
    const verdict = check(text, this.current, this.all);
    if (verdict === 'right' || verdict === 'typo') return this.#close(true, verdict);
    if (this.mode === 'practice' && verdict === 'partial') return { verdict, closed: false };
    if (this.mode === 'practice' && this.tries === 0) { this.tries = 1; return { verdict: 'wrong', closed: false, hint: hint(this.current) }; }
    return this.#close(false, 'wrong');
  }
  skip() { return this.open && this.current ? this.#close(false, 'skipped') : null; }
  #close(ok, verdict) {
    const part = this.current, clean = ok && this.tries === 0;
    if (!this.results.has(part.id)) this.results.set(part.id, clean ? 'right' : 'missed');
    this.streak = clean ? this.streak + 1 : 0; this.bestStreak = Math.max(this.bestStreak, this.streak);
    this.open = false; this.again = this.mode === 'practice' && !clean;
    if (!this.again) this.done.add(part.id);
    if (!this.again && this.queue.length === 1) this.ended = this.now();
    return { verdict, closed: true, ok, part };
  }
  next() {
    if (this.open) return;
    const part = this.queue.shift();
    if (this.again) this.queue.splice(Math.min(3, this.queue.length), 0, part);   // a miss comes back three questions later
    this.open = true; this.tries = 0; this.again = false;
  }
}
export const clock = (s) => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
