// MAT 1033 Intermediate Algebra study app. Phone first. Every practice answer was re-checked by SymPy at build time.
'use strict';
const D = window.DATA;
const KEY = 'mat1033.v1';
const TITLES = {}; D.bank.forEach(s => TITLES[s.sec] = s.title);
const TESTN = sec => (D.tests || {})[sec] || 1;                       // which test a section belongs to
const LOADED = [...new Set(D.bank.map(s => TESTN(s.sec)))].sort();   // tests that have material loaded
const ITEMS = [];
D.bank.forEach(s => s.items.forEach(it => { it.id = 'p' + hash(it.q + it.a); ITEMS.push(it); }));
D.concepts.forEach(c => c.id = 'c' + hash(c.t));

function h(tag, attrs, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (k === 'class') e.className = v;
    else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else if (v !== false && v != null) e.setAttribute(k, v);
  }
  for (const c of kids.flat()) if (c != null && c !== false) e.append(c.nodeType ? c : document.createTextNode(c));
  return e;
}
function hash(s) { let x = 5381; for (const c of s) x = ((x << 5) + x + c.charCodeAt(0)) | 0; return (x >>> 0).toString(36); }
const $ = (s, r = document) => r.querySelector(s);
const today = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
const shuffle = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

// ---------- exact fractions ----------
const gcd = (a, b) => b ? gcd(b, a % b) : Math.abs(a);
class Q {
  constructor(n, d = 1) { if (d < 0) { n = -n; d = -d; } const g = gcd(n, d) || 1; this.n = n / g; this.d = d / g; }
  add(o) { return new Q(this.n * o.d + o.n * this.d, this.d * o.d); }
  sub(o) { return this.add(new Q(-o.n, o.d)); }
  mul(o) { return new Q(this.n * o.n, this.d * o.d); }
  div(o) { return new Q(this.n * o.d, this.d * o.n); }
  is(n) { return this.n === n && this.d === 1; }
  get int() { return this.d === 1; }
  get val() { return this.n / this.d; }
  toString() { const s = this.n < 0 ? '\u2212' : ''; return s + (this.d === 1 ? Math.abs(this.n) : `${Math.abs(this.n)}/${this.d}`); }
}
function parseNum(s) {
  s = String(s).trim().replace(/\u2212/g, '-').replace(/^x\s*=\s*/i, '').replace(/\s+/g, '');
  let m;
  if ((m = s.match(/^(-?\d+)\/(-?\d+)$/)) && +m[2] !== 0) return new Q(+m[1], +m[2]);
  if ((m = s.match(/^-?\d+$/))) return new Q(+s, 1);
  if ((m = s.match(/^(-?)(\d*)\.(\d+)$/))) { const den = Math.pow(10, m[3].length); return new Q((m[1] ? -1 : 1) * (+(m[2] || '0') * den + +m[3]), den); }
  return null;
}

// ---------- storage ----------
let S = {q: {}, days: [], tot: {a: 0, r: 0}, cards: {}, teach: {}, mode: 'choices', labs: {bal: 0, nl: 0}};
let storageOK = true;
try { const raw = localStorage.getItem(KEY); if (raw) S = Object.assign(S, JSON.parse(raw)); } catch (e) { storageOK = false; }
function save() { const t = today(); if (!S.days.includes(t)) S.days.push(t); try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) { storageOK = false; } }
function streak() {
  let n = 0; const d = new Date(); const has = x => S.days.includes(`${x.getFullYear()}-${String(x.getMonth() + 1).padStart(2, '0')}-${String(x.getDate()).padStart(2, '0')}`);
  if (!has(d)) d.setDate(d.getDate() - 1);
  while (has(d)) { n++; d.setDate(d.getDate() - 1); }
  return n;
}

// ---------- routing ----------
let ui = {view: 'home', sub: null};
const root = $('#app');
function go(view, sub) { ui = {view, sub: sub || null}; window.scrollTo(0, 0); render(); }
function render() {
  root.replaceChildren(({home: vHome, learn: vLearn, gate: vGate, quiz: vQuiz, labs: vLabs, cards: vCards, teach: vTeach, plan: vPlan})[ui.view]());   // build first, then swap
  const cur = ({cards: 'learn', gate: 'quiz'})[ui.view] || ui.view;
  document.querySelectorAll('#tabs button').forEach(b => b.setAttribute('aria-current', b.dataset.v === cur ? 'page' : 'false'));
  try { window.claude?.hot?.snapshot(() => ({view: ui.view})); } catch (e) {}
}
const secStats = sec => {
  const it = ITEMS.filter(x => x.sec === sec); const done = it.filter(x => S.q[x.id] && S.q[x.id].last === 1).length;
  return {n: it.length, done, pct: it.length ? Math.round(100 * done / it.length) : 0};
};
const learnedSec = sec => { const l = LES().find(x => x.sec === sec); return !l || lessonDone(l.id); };   // no lesson for it, or the lesson is finished
const testSecs = n => D.bank.filter(s => TESTN(s.sec) === n);
const testItems = n => ITEMS.filter(x => TESTN(x.sec) === n);
const testPct = n => { const it = testItems(n); return it.length ? Math.round(100 * it.filter(x => S.q[x.id] && S.q[x.id].last === 1).length / it.length) : 0; };
const overall = () => { const d = ITEMS.filter(x => S.q[x.id] && S.q[x.id].last === 1).length; return Math.round(100 * d / ITEMS.length); };

// ---------- dates (as written in the syllabus; year assumed 2027) ----------
const MON = {Jan: 0, Feb: 1, Mar: 2, Apr: 3};
const YEAR = 2027;
function dateOf(label) { const m = label.match(/^([A-Za-z]{3})\.?\s+(\d+)/); return new Date(YEAR, MON[m[1]], +m[2]); }
const dayDiff = d => Math.round((d - new Date(new Date().setHours(0, 0, 0, 0))) / 864e5);
const WD = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
const TESTS = D.plan.filter(p => /^(TEST|FINAL)/.test(p.t)).map(p => ({label: p.d, d: dateOf(p.d), name: p.t.startsWith('FINAL') ? 'Final exam' : p.t.match(/^TEST \d/)[0].replace('TEST', 'Test'), t: p.t}));
const nextTest = () => TESTS.find(t => dayDiff(t.d) >= 0) || null;

// ---------- HOME ----------
function vHome() {
  const nt = nextTest(), acc = S.tot.a ? Math.round(100 * S.tot.r / S.tot.a) : null;
  const missed = ITEMS.filter(x => S.q[x.id] && S.q[x.id].last === 0).length;
  return h('div', {class: 'stack'},
    h('header', {class: 'hero'}, h('p', {class: 'eyebrow'}, 'MAT 1033 \u00b7 Intermediate Algebra'), h('h1', {}, 'Algebra'),
      h('p', {class: 'muted'}, 'Loaded: Test 1 (Chapter 10, 17.1, 17.3) and Test 2 (Chapters 11 and 12, 17.5). Every answer was checked by a computer algebra system.')),
    nt && h('button', {class: 'tile wide examcard', onclick: () => go('plan')}, h('span', {class: 'eyebrow'}, `${nt.name} \u00b7 ${nt.label} (date not confirmed)`), h('b', {}, `About ${dayDiff(nt.d)} days away`), h('span', {}, 'The syllabus dates look like last year\u2019s calendar. Tap to see why, and how you are graded.')),
    nextLessonCard(),
    h('div', {class: 'stats'}, stat(streak(), 'day streak'), stat(acc == null ? '\u2014' : acc + '%', 'answered right'), stat(overall() + '%', 'items mastered')),
    ...LOADED.flatMap(n => [h('h2', {}, `Test ${n} \u00b7 ${testPct(n)}% mastered`),
      ...D.bank.filter(s => TESTN(s.sec) === n).map(s => { const st = secStats(s.sec), bk = D.book[s.sec];
        return h('section', {class: 'card'}, h('div', {class: 'row'}, h('span', {class: 'tag'}, s.sec), h('span', {class: 'muted small'}, `${st.pct}% mastered`)),
          h('h3', {}, s.title), h('div', {class: 'bar'}, h('i', {style: `width:${st.pct}%`})),
          h('p', {class: 'muted small'}, `${st.n} problems \u00b7 book: ${bk.name}, p. ${bk.pg}`),
          secButtons(s.sec));
      })]),
    h('h2', {}, 'Jump in'),
    h('div', {class: 'grid2'},
      ...LOADED.map(n => h('button', {class: 'tile', onclick: () => go('quiz', {run: {mode: 'test', test: n, all: testSecs(n).every(x => !learnedSec(x.sec))}})}, h('b', {}, `Test ${n} practice`), h('span', {}, '20 mixed, only what you have learned'))),
      h('button', {class: 'tile', onclick: () => go('quiz', {run: {mode: 'misses'}})}, h('b', {}, 'Review misses'), h('span', {}, missed + ' to fix')),
      h('button', {class: 'tile', onclick: () => go('labs')}, h('b', {}, 'Labs'), h('span', {}, 'Balance, number line, slope, lines')),
      h('button', {class: 'tile', onclick: () => go('teach')}, h('b', {}, 'Teach it'), h('span', {}, 'Explain it to a friend'))),
    h('p', {class: 'muted small'}, storageOK ? 'Progress saves on this device in this browser.' : 'This browser blocked saving, so progress resets when you close the page.'));
}
function nextLessonCard() {
  const nx = nextLesson(); if (!nx) return null;
  return h('button', {class: 'tile wide examcard', onclick: () => openLesson(nx.id)}, h('span', {class: 'eyebrow'}, lessonStarted(nx.id) ? 'Continue learning' : 'Start here'), h('b', {}, nx.title), h('span', {}, nx.goal));
}
function secButtons(sec) {
  const les0 = LES().find(l => l.sec === sec), ld = les0 && lessonDone(les0.id);
  return h('div', {class: 'row gap'}, les0 && h('button', {class: 'btn' + (ld ? '' : ' primary'), onclick: () => openLesson(les0.id)}, ld ? 'Review lesson' : 'Learn it'),
    h('button', {class: 'btn' + (ld || !les0 ? ' primary' : ''), onclick: () => lessonGate(sec, () => go('quiz', {run: {sec}}))}, 'Practice'));
}
const stat = (n, l) => h('div', {class: 'stat'}, h('b', {}, String(n)), h('span', {}, l));

// ---------- PRACTICE ----------
let run = null;
function vQuiz() {
  if (ui.sub && ui.sub.run && !run) startRun(ui.sub.run);
  ui.sub = null;
  if (!run) return menu();
  return run.finished ? results() : question();
}
function menu() {
  const modes = [['choices', 'Choices'], ['type', 'Type answer'], ['paper', 'Paper first']];
  return h('div', {class: 'stack'}, h('h1', {}, 'Practice'),
    h('p', {class: 'muted'}, 'Real tests may not give answer choices, so once a topic feels familiar, also practice with Type answer or Paper first.'),
    h('div', {class: 'seg'}, modes.map(([k, l]) => h('button', {'aria-pressed': String(S.mode === k), onclick: () => { S.mode = k; save(); render(); }}, l))),
    h('p', {class: 'muted small'}, S.mode === 'choices' ? 'Pick from four answers. Wrong choices name the mistake that leads to them.' : S.mode === 'type' ? 'Type the number. Fractions like 3/2 and decimals both work. Items whose answer is not a single number still use choices.' : 'Work it out on paper, then reveal the answer and steps and mark yourself.'),
    ...LOADED.flatMap(n => { const secs = testSecs(n), got = secs.filter(x => learnedSec(x.sec)).length;
      return [h('button', {class: 'tile wide', onclick: () => startRunGo({mode: 'test', test: n, all: got === 0})}, h('b', {}, `Test ${n} practice test`), h('span', {}, got === 0 ? 'No lessons finished yet, so this uses every section' : `20 mixed problems from the ${got} of ${secs.length} sections you have learned \u00b7 graded at the end`)),
        got > 0 && got < secs.length && h('button', {class: 'linkbtn', onclick: () => startRunGo({mode: 'test', test: n, all: true})}, `Include the sections I have not learned yet (all ${secs.length})`)]; }),
    h('button', {class: 'tile wide', onclick: () => startRunGo({mode: 'misses'})}, h('b', {}, 'Review misses'), h('span', {}, 'Problems you got wrong last time')),
    ...D.bank.map(s => h('button', {class: 'tile wide', onclick: () => lessonGate(s.sec, () => go('quiz', {run: {sec: s.sec}}))}, h('b', {}, `${s.sec} ${s.title}`), h('span', {}, `${secStats(s.sec).done} of ${s.items.length} mastered \u00b7 ` + ((LES().find(l => l.sec === s.sec) && !lessonDone(LES().find(l => l.sec === s.sec).id)) ? 'lesson not taken yet' : 'lesson done')))));
}
function startRunGo(o) { startRun(o); render(); }
function startRun(o) {
  let pool, n = 10, test = false, title;
  if (o.mode === 'test') { const tn = o.test || 1; pool = testItems(tn).filter(x => o.all || learnedSec(x.sec)); n = 20; test = true; title = `Test ${tn} practice test`; }
  else if (o.mode === 'misses') { pool = ITEMS.filter(x => S.q[x.id] && S.q[x.id].last === 0); title = 'Review misses'; }
  else { pool = ITEMS.filter(x => x.sec === o.sec); title = `${o.sec} ${TITLES[o.sec]}`; }
  pool = shuffle(pool).slice(0, n);
  if (!pool.length) { run = null; return; }
  run = {title, test, o, items: pool.map(x => ({x, opts: shuffle([{t: x.a, ok: true}, ...x.d.map(d => ({t: d.t, why: d.why}))]), pick: null, typed: '', revealed: false, ok: null})), i: 0, finished: false};
}
function promptOf(x) {
  if (x.pr) return x.pr;
  if (x.sec === '10.2' || x.sec === '10.3') return 'Solve for x:';
  if (x.ask) return `Solve, and write the answer ${x.ask}:`;
  return null;
}
function modeFor(x) { return run.test ? 'choices' : S.mode === 'type' && x.kind === 'num' ? 'type' : S.mode === 'type' ? 'choices' : S.mode; }
function question() {
  const it = run.items[run.i], x = it.x, mode = modeFor(x), done = it.ok != null;
  const el = h('div', {class: 'stack'},
    h('div', {class: 'row'}, h('span', {class: 'tag'}, x.sec + ' ' + TITLES[x.sec].split(' ')[0]), h('span', {class: 'muted small'}, `${run.i + 1} / ${run.items.length}`)),
    h('div', {class: 'bar'}, h('i', {style: `width:${100 * run.i / run.items.length}%`})),
    promptOf(x) && h('p', {class: 'muted'}, promptOf(x)), h('p', {class: 'qtext'}, FM(x.q)));
  if (mode === 'choices') {
    el.append(h('div', {class: 'opts'}, it.opts.map((o, k) => {
      let cls = 'opt';
      if (done && !run.test) { if (o.ok) cls += ' right'; else if (k === it.pick) cls += ' wrong'; } else if (it.pick === k) cls += ' picked';
      return h('button', {class: cls, disabled: done && !run.test ? '' : null, onclick: () => choose(k)}, FM(o.t));
    })));
  } else if (mode === 'type') {
    if (!done) {
      const inp = h('input', {class: 'typed', id: 'ans', type: 'text', inputmode: 'text', autocomplete: 'off', placeholder: 'Your answer, like 4 or \u22123/2', value: it.typed, oninput: e => { it.typed = e.target.value; }, onkeydown: e => { if (e.key === 'Enter') checkTyped(); }});
      el.append(inp, h('button', {class: 'btn primary', onclick: checkTyped}, 'Check'));
    } else el.append(h('p', {class: 'qtext'}, 'You typed: ' + (it.typed || '\u2014')));
  } else {
    if (!it.revealed) el.append(h('p', {class: 'muted'}, 'Work it out on paper first.'), h('button', {class: 'btn primary', onclick: () => { it.revealed = true; render(); }}, 'Reveal answer and steps'));
    else if (!done) el.append(...reveal(x), h('p', {}, 'How did you do?'), h('div', {class: 'row gap'}, h('button', {class: 'btn bad', onclick: () => selfMark(false)}, 'I missed it'), h('button', {class: 'btn good', onclick: () => selfMark(true)}, 'I got it')));
  }
  if (done && !run.test) { el.append(feedback(it)); }
  if (done || (run.test && it.pick != null)) el.append(h('button', {class: 'btn primary', onclick: next}, run.i + 1 === run.items.length ? 'See results' : 'Next'));
  return el;
}
const reveal = x => [h('section', {class: 'card'}, h('b', {}, FM('Answer: ' + x.a)), stepList(x.steps), checked(x))];
const checked = x => h('p', {class: 'small muted'}, h('span', {class: 'tag'}, 'checked'), ' This question and answer were re-solved by a computer algebra system.');
function feedback(it) {
  const x = it.x, good = it.ok;
  const chosen = it.pick != null ? it.opts[it.pick] : null;
  return h('section', {class: 'card fb ' + (good ? 'good' : 'bad')}, h('b', {}, good ? 'Correct' : 'Not quite'),
    !good && chosen && chosen.why && h('p', {}, `That choice comes from this mistake: ${chosen.why}.`),
    !good && h('p', {class: 'right-text'}, FM('Answer: ' + x.a)),
    h('p', {class: 'muted small'}, 'Steps'), stepList(x.steps), checked(x));
}
function choose(k) {
  const it = run.items[run.i]; if (it.ok != null && !run.test) return;
  it.pick = k; it.ok = !!it.opts[k].ok;
  if (!run.test) record(it);
  render();
}
function checkTyped() {
  const it = run.items[run.i]; const got = parseNum(it.typed), want = parseNum(it.x.an);
  if (!got) { alert_('Type a number such as 4, \u22123/2 or 1.5.'); return; }
  it.ok = got.n === want.n && got.d === want.d; record(it); render();
}
function selfMark(ok) { const it = run.items[run.i]; it.ok = ok; record(it); render(); }
function record(it) {
  const s = S.q[it.x.id] || {seen: 0, right: 0, last: null}; s.seen++; if (it.ok) s.right++; s.last = it.ok ? 1 : 0; S.q[it.x.id] = s;
  S.tot.a++; if (it.ok) S.tot.r++; save();
}
function next() {
  const it = run.items[run.i]; if (run.test && it.ok == null) it.ok = false;
  if (run.test) record(it);
  if (run.i + 1 >= run.items.length) run.finished = true; else run.i++;
  render();
}
let note = '';
function alert_(m) { note = m; const e = $('#note'); if (e) e.textContent = m; else root.prepend(h('p', {id: 'note', class: 'right-text'}, m)); }
function results() {
  const n = run.items.length, right = run.items.filter(i => i.ok).length, pct = Math.round(100 * right / n), wrong = run.items.filter(i => !i.ok);
  return h('div', {class: 'stack'}, h('h1', {}, run.title),
    h('section', {class: 'card center'}, h('p', {class: 'big'}, `${right} / ${n}`), h('p', {class: 'muted'}, `${pct}%` + (pct === 100 ? ' \u2014 perfect' : pct >= 90 ? ' \u2014 A range' : ' \u2014 keep going'))),
    wrong.length ? h('h2', {}, 'Review what you missed') : h('p', {}, 'No misses.'),
    ...wrong.map(it => h('section', {class: 'card'}, h('b', {}, (promptOf(it.x) ? promptOf(it.x) + ' ' : ''), FM(it.x.q)), h('p', {class: 'right-text'}, FM('Answer: ' + it.x.a)),
      it.pick != null && it.opts[it.pick] && it.opts[it.pick].why && h('p', {class: 'muted small'}, 'Your choice: ' + it.opts[it.pick].t + ' \u2014 ' + it.opts[it.pick].why),
      stepList(it.x.steps))),
    h('div', {class: 'row gap'}, h('button', {class: 'btn', onclick: () => { run = null; render(); }}, 'Menu'),
      h('button', {class: 'btn primary', onclick: () => { const o = run.o; run = null; startRun(o); render(); }}, 'Go again')));
}

// ---------- LABS ----------
let lab = null;
function vLabs() {
  if (lab === 'bal') return labBal();
  if (lab === 'nl') return labNl();
  if (lab === 'sp') return h('div', {class: 'stack'}, back(), h('h1', {}, 'Slope explorer'), h('p', {class: 'muted'}, 'Tap two points. The picture shows the rise, the run, and the slope.'), slopePlay({challenge: true}));
  if (lab === 'sy') return h('div', {class: 'stack'}, back(), h('h1', {}, 'Systems lab'), h('p', {class: 'muted'}, 'Two lines make a system. Build both lines and see where they cross.'), sysPlay({challenge: true}));
  if (lab === 'iq') return h('div', {class: 'stack'}, back(), h('h1', {}, 'Inequality lab'), h('p', {class: 'muted'}, 'Change the line and the symbol. Tap points to find out which side is the solution.'), ineqPlay());
  if (lab === 'mb') return h('div', {class: 'stack'}, back(), h('h1', {}, 'Line builder'), h('p', {class: 'muted'}, 'Change the rise, the run and the y-intercept. Watch the equation change with the line.'), mbPlay({challenge: true}));
  const tile = (id, t, d) => h('button', {class: 'tile wide', onclick: () => { lab = id; render(); }}, h('b', {}, t), h('span', {}, d));
  return h('div', {class: 'stack'}, h('h1', {}, 'Labs'), h('p', {class: 'muted'}, 'Learn by doing. Try a move, see what it does, undo it, try another.'),
    tile('bal', 'Balance and tiles', 'Do the same thing to both sides until x is alone'),
    tile('nl', 'Number-line builder', 'Graph inequality answers: place dots, then shade'),
    tile('sp', 'Slope explorer', 'Tap two points and see rise over run'),
    tile('mb', 'Line builder', 'Match a hidden line by setting slope and intercept'),
    tile('sy', 'Systems lab', 'Build two lines and find where they cross'),
    tile('iq', 'Inequality lab', 'Shade a region and test points'));
}
const back = () => h('button', {class: 'linkbtn', onclick: () => { lab = null; render(); }}, '\u2190 All labs');

// ---- Balance lab
let bal = null;
function newBal(level) {
  const nz = () => { let v; do v = Math.floor(Math.random() * 19) - 9; while (v === 0); return v; };
  const x0 = nz(); let a = 1, b = 0, c = 0, d = 0;
  if (level === 1) { b = Math.floor(Math.random() * 12) + 1; if (Math.random() < .5) b = -b; d = x0 + b; }
  else if (level === 2) { a = 2 + Math.floor(Math.random() * 4); b = Math.floor(Math.random() * 13) - 6; if (b === 0) b = 3; d = a * x0 + b; }
  else { a = 3 + Math.floor(Math.random() * 3); c = 1 + Math.floor(Math.random() * 2); b = Math.floor(Math.random() * 13) - 6; if (b === 0) b = -2; d = (a - c) * x0 + b; }
  const L = {x: new Q(a), c: new Q(b)}, Rr = {x: new Q(c), c: new Q(d)};
  bal = {level, x0, eq: {L, R: Rr}, hist: [{note: 'Start', eq: {L, R: Rr}}], op: 'add', target: 'num', n: 1, hint: ''};
}
const cp = e => ({L: {x: e.L.x, c: e.L.c}, R: {x: e.R.x, c: e.R.c}});
function termText(xq, cq) {
  let s = '';
  if (!xq.is(0)) s = xq.is(1) ? 'x' : xq.is(-1) ? '\u2212x' : xq + 'x';
  if (!cq.is(0) || s === '') s += s === '' ? String(cq) : (cq.n > 0 ? ' + ' + cq : ' \u2212 ' + new Q(-cq.n, cq.d));
  return s;
}
const eqText = e => `${termText(e.L.x, e.L.c)} = ${termText(e.R.x, e.R.c)}`;
function tilesFor(xq, cq) {
  const wrap = h('div', {class: 'tiles'});
  if (!xq.is(0)) {
    if (xq.int && Math.abs(xq.n) <= 10) for (let i = 0; i < Math.abs(xq.n); i++) wrap.append(h('div', {class: 'tile-x' + (xq.n < 0 ? ' neg' : '')}, xq.n < 0 ? '\u2212x' : 'x'));
    else wrap.append(h('span', {class: 'tag'}, termText(xq, new Q(0)).replace(/^$/, '')));
  }
  if (!cq.is(0)) {
    if (cq.int && Math.abs(cq.n) <= 16) for (let i = 0; i < Math.abs(cq.n); i++) wrap.append(h('div', {class: 'tile-1' + (cq.n < 0 ? ' neg' : '')}, cq.n < 0 ? '\u2212' : '1'));
    else wrap.append(h('span', {class: 'tag'}, String(cq)));
  }
  if (xq.is(0) && cq.is(0)) wrap.append(h('span', {class: 'muted small'}, '0'));
  return wrap;
}
const solved = e => (e.L.x.is(1) && e.L.c.is(0) && e.R.x.is(0)) ? e.R.c : (e.R.x.is(1) && e.R.c.is(0) && e.L.x.is(0)) ? e.L.c : null;
function applyOp() {
  const b = bal, n = new Q(b.n), e = cp(b.eq); let note;
  const sgn = b.op === 'add' ? 1 : -1;
  if (b.op === 'add' || b.op === 'sub') {
    if (b.target === 'num') { e.L.c = e.L.c.add(n.mul(new Q(sgn))); e.R.c = e.R.c.add(n.mul(new Q(sgn))); note = `${b.op === 'add' ? 'Add' : 'Subtract'} ${b.n} on both sides`; }
    else { e.L.x = e.L.x.add(n.mul(new Q(sgn))); e.R.x = e.R.x.add(n.mul(new Q(sgn))); note = `${b.op === 'add' ? 'Add' : 'Subtract'} ${b.n}x on both sides`; }
  } else {
    const f = b.op === 'mul' ? (a => a.mul(n)) : (a => a.div(n));
    e.L.x = f(e.L.x); e.L.c = f(e.L.c); e.R.x = f(e.R.x); e.R.c = f(e.R.c);
    note = `${b.op === 'mul' ? 'Multiply' : 'Divide'} both sides by ${b.n}`;
  }
  b.eq = e; b.hist.push({note, eq: cp(e)}); b.hint = ''; render();
}
function hintText() {
  const e = bal.eq;
  if (!e.R.x.is(0) && !e.L.x.is(0)) return `Move the x terms together: ${e.R.x.n > 0 ? 'subtract' : 'add'} ${new Q(Math.abs(e.R.x.n), e.R.x.d)}x on both sides.`;
  if (!e.L.c.is(0) && !e.R.c.is(0)) return `Move the numbers away from x: ${e.L.c.n > 0 ? 'subtract' : 'add'} ${new Q(Math.abs(e.L.c.n), e.L.c.d)} on both sides.`;
  if (!e.L.x.is(1)) return `Divide both sides by ${e.L.x}.`;
  return 'You are done. Check your answer.';
}
function labBal() {
  if (!bal) newBal(1);
  const b = bal, e = b.eq, sol = solved(e);
  const el = h('div', {class: 'stack'}, back(), h('h1', {}, 'Balance and tiles'), h('p', {class: 'muted small'}, 'Get x alone. The app does each move to both sides.'),
    h('div', {class: 'seg compact'}, [[1, 'x + b = d'], [2, 'ax + b = d'], [3, 'Both sides']].map(([l, t]) => h('button', {'aria-pressed': String(b.level === l), onclick: () => { newBal(l); render(); }}, t))),
    h('div', {class: 'eqn', id: 'eqn'}, FM(eqText(e))),
    h('div', {class: 'pans'}, h('div', {class: 'pan'}, h('b', {class: 'small muted'}, 'Left side'), tilesFor(e.L.x, e.L.c)), h('div', {class: 'pan'}, h('b', {class: 'small muted'}, 'Right side'), tilesFor(e.R.x, e.R.c))));
  if (sol) {
    const chk = b.hist[0].eq; const val = v => chk.L.x.mul(v).add(chk.L.c);
    const lhs = val(sol), rhs = chk.R.x.mul(sol).add(chk.R.c);
    S.labs.bal++; save();
    el.append(h('section', {class: 'card fb good'}, h('b', {}, `Solved: x = ${sol}`), h('p', {}, `You used ${b.hist.length - 1} steps. Check in the starting equation: left side = ${lhs}, right side = ${rhs}.`),
      h('button', {class: 'btn primary', onclick: () => { newBal(b.level); render(); }}, 'New puzzle')));
  } else {
    el.append(h('div', {class: 'seg compact'}, [['add', 'Add'], ['sub', 'Subtract'], ['mul', 'Multiply'], ['div', 'Divide']].map(([k, t]) => h('button', {'aria-pressed': String(b.op === k), onclick: () => { b.op = k; render(); }}, t))));
    if (b.op === 'add' || b.op === 'sub') el.append(h('div', {class: 'seg compact'}, [['num', 'a number'], ['x', 'some x']].map(([k, t]) => h('button', {'aria-pressed': String(b.target === k), onclick: () => { b.target = k; render(); }}, t))));
    el.append(h('div', {class: 'applyrow'}, h('button', {class: 'btn', 'aria-label': 'Smaller', onclick: () => { b.n = Math.max(1, b.n - 1); render(); }}, '\u2212'), h('b', {id: 'nval'}, String(b.n)), h('button', {class: 'btn', 'aria-label': 'Bigger', onclick: () => { b.n = Math.min(20, b.n + 1); render(); }}, '+'),
      h('button', {class: 'btn primary', id: 'apply', onclick: applyOp}, 'Do it to both sides')),
      h('div', {class: 'row gap'}, h('button', {class: 'btn', onclick: () => { if (b.hist.length > 1) { b.hist.pop(); b.eq = cp(b.hist[b.hist.length - 1].eq); b.hint = ''; render(); } }}, 'Undo'),
        h('button', {class: 'btn', onclick: () => { b.hint = hintText(); render(); }}, 'Hint')),
      b.hint && h('p', {class: 'right-text'}, b.hint));
  }
  if (b.hist.length > 1) el.append(h('div', {class: 'hist'}, b.hist.slice(1).map(s => h('span', {}, FM(`${s.note}: ${eqText(s.eq)}`)))));
  return el;
}

// ---- Number-line lab
let nl = null;
const XL = v => 20 + (v + 10) * 19;
function newNl() {
  const pool = ITEMS.filter(x => x.iv && x.iv.every(r => (r.lo == null || Math.abs(+r.lo) <= 10) && (r.hi == null || Math.abs(+r.hi) <= 10)));
  nl = {x: pool[Math.floor(Math.random() * pool.length)], pts: {}, shade: {}, res: null};
}
function regionsOf(pts) { const v = Object.keys(pts).map(Number).sort((a, b) => a - b); return v; }
function userHas(v) {
  const p = nl.pts; if (p[v] != null) return p[v] === 'closed';
  const sorted = regionsOf(p); const idx = sorted.filter(q => q < v).length; return !!nl.shade[idx];
}
function truthHas(iv, v) { return iv.some(r => (r.lo == null || v > +r.lo || (r.lc && v === +r.lo)) && (r.hi == null || v < +r.hi || (r.hc && v === +r.hi))); }
function checkNl() {
  const iv = nl.x.iv, samples = new Set(); for (let v = -13; v <= 13; v += 0.5) samples.add(v);
  iv.forEach(r => [r.lo, r.hi].forEach(e => { if (e != null) { samples.add(+e); samples.add(+e + .25); samples.add(+e - .25); } }));
  regionsOf(nl.pts).forEach(v => { samples.add(v); samples.add(v + .25); samples.add(v - .25); });
  let ok = true; for (const v of samples) if (truthHas(iv, v) !== userHas(v)) { ok = false; break; }
  const want = [...new Set(iv.flatMap(r => [r.lo, r.hi]).filter(v => v != null).map(Number))].sort((a, b) => a - b), got = regionsOf(nl.pts);
  let msg = '';
  if (!ok) {
    if (want.join() !== got.join()) msg = 'The boundary points are not where the sign changes. Solve the inequality first, then mark those numbers.';
    else if (iv.length && want.some(w => { const r = iv.filter(r => +r.lo === w || +r.hi === w); const closed = r.some(r => (+r.lo === w && r.lc) || (+r.hi === w && r.hc)); return (nl.pts[w] === 'closed') !== closed; })) msg = 'Check open and closed dots. Closed (filled) means the endpoint is included.';
    else msg = 'The dots are right. Check which regions you shaded.';
  } else { S.labs.nl++; save(); }
  nl.res = {ok, msg};
}
function nudge(d) {
  const v = nl.last, t = v + d; if (t < -10 || t > 10 || nl.pts[t] != null) return;
  nl.pts[t] = nl.pts[v]; delete nl.pts[v]; nl.last = t; nl.shade = {}; nl.res = null; render();
}
function labNl() {
  if (!nl) newNl();
  const x = nl.x, pts = regionsOf(nl.pts);
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); svg.setAttribute('viewBox', '0 0 420 170'); svg.setAttribute('role', 'img'); svg.setAttribute('aria-label', 'Number line from minus 10 to 10');
  const mk = (n, a) => { const e = document.createElementNS('http://www.w3.org/2000/svg', n); for (const [k, v] of Object.entries(a)) e.setAttribute(k, v); return e; };
  // shading bands (lower half) per region
  const bounds = [-Infinity, ...pts, Infinity];
  for (let k = 0; k < bounds.length - 1; k++) {
    const xa = bounds[k] === -Infinity ? 2 : XL(bounds[k]), xb = bounds[k + 1] === Infinity ? 418 : XL(bounds[k + 1]);
    const on = !!nl.shade[k];
    const band = mk('rect', {x: xa, y: 96, width: Math.max(0, xb - xa), height: 66, fill: on ? '#4cc3e6' : 'transparent', 'fill-opacity': on ? .35 : 1, stroke: 'var(--line)', 'stroke-dasharray': '3 3', 'data-region': k, style: 'cursor:pointer'});
    band.addEventListener('click', () => { nl.shade[k] = !nl.shade[k]; nl.res = null; render(); });
    svg.append(band);
    if (on) svg.append(mk('line', {x1: xa, y1: 60, x2: xb, y2: 60, stroke: '#0a6c8f', 'stroke-width': 7, 'stroke-linecap': 'butt', 'pointer-events': 'none'}));
  }
  svg.append(mk('line', {x1: 2, y1: 60, x2: 418, y2: 60, stroke: 'var(--muted)', 'stroke-width': 2, 'pointer-events': 'none'}));
  for (let v = -10; v <= 10; v++) {
    svg.append(mk('line', {x1: XL(v), y1: 52, x2: XL(v), y2: 68, stroke: 'var(--muted)', 'stroke-width': v % 5 === 0 ? 2 : 1, 'pointer-events': 'none'}));
    if (v % 2 === 0) { const t = mk('text', {x: XL(v), y: 86, 'text-anchor': 'middle', 'font-size': 11, fill: 'var(--muted)', 'pointer-events': 'none'}); t.textContent = String(v).replace('-', '\u2212'); svg.append(t); }
  }
  for (let v = -10; v <= 10; v++) {
    const hit = mk('rect', {x: XL(v) - 9.5, y: 0, width: 19, height: 92, fill: 'transparent', 'data-tick': v, style: 'cursor:pointer'});
    hit.addEventListener('click', () => { const s = nl.pts[v]; if (!s) nl.pts[v] = 'open'; else if (s === 'open') nl.pts[v] = 'closed'; else delete nl.pts[v]; nl.last = nl.pts[v] ? v : null; nl.shade = {}; nl.res = null; render(); });
    svg.append(hit);
  }
  pts.forEach(v => svg.append(mk('circle', {cx: XL(v), cy: 60, r: 7, fill: nl.pts[v] === 'closed' ? '#0a6c8f' : 'var(--surface)', stroke: '#0a6c8f', 'stroke-width': 3, 'pointer-events': 'none'})));
  const hint = mk('text', {x: 210, y: 132, 'text-anchor': 'middle', 'font-size': 12, fill: 'var(--muted)', 'pointer-events': 'none'}); hint.textContent = 'tap below to shade a region';
  svg.append(hint);
  const el = h('div', {class: 'stack'}, back(), h('h1', {}, 'Number-line builder'),
    h('p', {class: 'muted'}, 'Solve it on paper, then graph the answer. Tap a number to place a dot: once for open, twice for closed, three times to remove. If it lands on the wrong number, nudge it with the arrows. Tap the lower area to shade a region.'),
    h('section', {class: 'card'}, h('p', {class: 'muted small'}, 'Graph the solution of'), h('p', {class: 'qtext'}, FM(x.q))),
    h('div', {class: 'nlwrap'}, svg),
    nl.last != null && nl.pts[nl.last] && h('div', {class: 'row gap', id: 'nudge'}, h('button', {class: 'btn', 'aria-label': 'Move dot left', onclick: () => nudge(-1)}, '\u25c0'),
      h('span', {class: 'center small'}, `Dot at ${String(nl.last).replace('-', '\u2212')} (${nl.pts[nl.last]})`), h('button', {class: 'btn', 'aria-label': 'Move dot right', onclick: () => nudge(1)}, '\u25b6')),
    h('div', {class: 'row gap'}, h('button', {class: 'btn', onclick: () => { nl.pts = {}; nl.shade = {}; nl.res = null; render(); }}, 'Clear'), h('button', {class: 'btn primary', id: 'nlcheck', onclick: () => { checkNl(); render(); }}, 'Check')));
  if (nl.res) {
    el.append(h('section', {class: 'card fb ' + (nl.res.ok ? 'good' : 'bad')}, h('b', {}, nl.res.ok ? 'Correct' : 'Not yet'), nl.res.msg && h('p', {}, nl.res.msg),
      nl.res.ok && h('p', {}, FM('Answer: ' + x.a)), nl.res.ok && stepList(x.steps),
      h('button', {class: 'btn primary', onclick: () => { newNl(); render(); }}, nl.res.ok ? 'Next problem' : 'Skip this one')));
  }
  return el;
}

// ---------- CONCEPTS ----------
let csess = null;
function vCards() {
  if (!csess) { const t = today(); csess = {queue: shuffle(D.concepts.filter(c => !S.cards[c.id] || S.cards[c.id].due <= t)).slice(0, 15), flipped: false, done: 0}; csess.total = csess.queue.length; }
  const s = csess;
  if (!s.queue.length) return h('div', {class: 'stack'}, h('button', {class: 'linkbtn', onclick: () => go('learn')}, '\u2190 Learn'), h('h1', {}, 'Concepts'), h('section', {class: 'card center'}, h('h3', {}, s.total ? 'Session done' : 'Nothing due'),
    h('p', {class: 'muted'}, 'Your instructor suggests keeping all the concepts together to review before each test. Missed cards come back sooner.'), h('button', {class: 'btn primary', onclick: () => { csess = null; render(); }}, 'Check again')));
  const c = s.queue[0];
  const card = h('button', {class: 'flash', onclick: () => { s.flipped = !s.flipped; render(); }, 'aria-label': 'Flip card'},
    h('span', {class: 'tag'}, c.sec), s.flipped ? h('span', {class: 'stack'}, h('span', {}, FM(c.b)), h('span', {class: 'muted'}, FM('Example: ' + c.ex))) : h('span', {class: 'flash-text'}, c.t), h('span', {class: 'muted small'}, s.flipped ? 'Tap to see the title' : 'Tap to flip'));
  const out = h('div', {class: 'stack'}, h('button', {class: 'linkbtn', onclick: () => go('learn')}, '\u2190 Learn'), h('h1', {}, 'Concepts'), h('p', {class: 'muted small'}, `${s.done} of ${s.total} done`), card);
  if (s.flipped) {
    out.append(c.pg ? h('p', {class: 'source'}, h('span', {class: 'tag'}, 'Book p. ' + c.pg), ' ' + D.book[c.sec].name.split(' (')[0]) : h('p', {class: 'source'}, h('span', {class: 'tag'}, c.sec)),
      h('p', {class: 'small muted'}, 'The example was checked by a computer algebra system.'),
      h('div', {class: 'row gap'}, h('button', {class: 'btn bad', onclick: () => gradeC(c, false)}, 'Missed it'), h('button', {class: 'btn good', onclick: () => gradeC(c, true)}, 'Got it')));
  }
  return out;
}
function gradeC(c, ok) {
  const st = S.cards[c.id] || {box: 0, due: today()}, days = [0, 0, 1, 3, 7, 14];
  st.box = ok ? Math.min(5, st.box + 1) : 1; const d = new Date(); d.setDate(d.getDate() + days[st.box]); st.due = d.toISOString().slice(0, 10); S.cards[c.id] = st; save();
  csess.queue.shift(); if (ok) csess.done++; else csess.queue.push(c); csess.flipped = false; render();
}

// ---------- TEACH ----------
let teach = {id: null, text: '', res: null, busy: false};
let samp = null; (async () => { try { samp = await window.claude?.use('sample'); } catch (e) { samp = null; } })();
function vTeach() {
  if (!teach.id) return h('div', {class: 'stack'}, h('h1', {}, 'Teach it'),
    h('p', {class: 'muted'}, 'Your syllabus says to explain a topic and try to teach a friend. Pick one and write what you would say.'),
    ...D.teach.map(t => h('button', {class: 'tile wide', onclick: () => { teach = {id: t.id, text: '', res: null, busy: false}; render(); }}, h('b', {}, t.topic), h('span', {}, S.teach[t.id] ? `best ${S.teach[t.id]}%` : 'not tried yet'))));
  const t = D.teach.find(x => x.id === teach.id);
  const ta = h('textarea', {id: 'explain', rows: 6, placeholder: 'Explain it like you are talking to a friend\u2026', oninput: e => { teach.text = e.target.value; }}, teach.text);
  const out = h('div', {class: 'stack'}, h('button', {class: 'linkbtn', onclick: () => { teach.id = null; render(); }}, '\u2190 All topics'), h('h1', {}, t.topic), h('section', {class: 'card'}, h('p', {}, t.friend)), ta,
    h('button', {class: 'btn primary', disabled: teach.busy ? '' : null, onclick: () => checkTeach(t)}, teach.busy ? 'Checking\u2026' : 'Check my explanation'));
  if (teach.res) {
    const r = teach.res;
    out.append(h('section', {class: 'card'}, h('b', {}, `You covered ${r.cov.filter(Boolean).length} of ${t.points.length} key points`), r.tip && h('p', {}, r.tip),
      ...t.points.map((p, k) => h('div', {class: 'kp ' + (r.cov[k] ? 'yes' : 'no')}, h('b', {}, (r.cov[k] ? '\u2713 ' : '\u2717 ') + p.t)))),
      h('p', {class: 'muted small'}, 'The key points are the standard procedure for this class, not quotes from the book. ' + (r.how === 'claude' ? 'Claude checked your answer against only these points.' : 'Keyword match only, so a good answer worded differently can be missed.')));
  }
  return out;
}
async function checkTeach(t) {
  const text = teach.text.trim();
  if (text.length < 20) { teach.res = {cov: t.points.map(() => false), tip: 'Write at least a couple of sentences first.', how: 'kw'}; render(); return; }
  teach.busy = true; render(); let res = null;
  if (samp) {
    try {
      const list = t.points.map((p, k) => `${k}: ${p.t}`).join('\n');
      const r = await samp.json(`You are grading a student's explanation of an algebra idea. Judge ONLY whether the explanation covers each key point below, in the student's own words. Do not add or correct any math beyond these points. Be generous with wording but strict about meaning.\n\nKey points:\n${list}\n\nStudent explanation:\n"""${text}"""\n\nReturn JSON only: {"covered":[true or false for each key point in order],"tip":"one short encouraging sentence naming what to add next, based only on the key points"}`, {modelTier: 'default'});
      if (Array.isArray(r.covered) && r.covered.length === t.points.length) res = {cov: r.covered.map(Boolean), tip: String(r.tip || ''), how: 'claude'};
    } catch (e) { res = null; }
  }
  if (!res) { const low = text.toLowerCase(); res = {cov: t.points.map(p => p.kw.some(k => low.includes(k.toLowerCase()))), tip: '', how: 'kw'}; }
  const pct = Math.round(100 * res.cov.filter(Boolean).length / t.points.length); S.teach[t.id] = Math.max(S.teach[t.id] || 0, pct); save();
  teach.res = res; teach.busy = false; render();
}

// ---------- PLAN ----------
function vPlan() {
  const nt = nextTest(), toStart = dayDiff(dateOf('Jan. 12'));
  const dates = D.plan.map(p => dateOf(p.d)), off = dates.filter(d => d.getDay() !== 1 && d.getDay() !== 3).length;
  const out = h('div', {class: 'stack'}, h('button', {class: 'linkbtn', onclick: () => go('home')}, '\u2190 Home'), h('h1', {}, 'Course plan'),
    h('section', {class: 'card warn'}, h('b', {}, 'Check these dates in Canvas'),
      h('p', {}, `The syllabus lists dates without a year. In 2027, ${off} of the ${dates.length} dates fall on a day other than Monday or Wednesday, when your class meets. They match the 2026 calendar, so the handout may be last year\u2019s. Dates below are shown as written, with the 2027 weekday.`),
      h('p', {}, 'Test 4 is listed as Mar. 20, but it comes before the Mar. 23 and Mar. 25 sessions that lead up to it, so that is probably a typo.')),
    nt && h('section', {class: 'card'}, h('span', {class: 'tag'}, `${nt.name} \u00b7 ${nt.label} (unconfirmed)`), h('h3', {}, `About ${dayDiff(nt.d)} days to go`), h('p', {class: 'muted'}, nt.t.replace(/^TEST \d: |^FINAL EXAM /, ''))),
    h('section', {class: 'card'}, h('b', {}, 'How you are graded'),
      h('p', {}, 'Tests 35% \u00b7 Final exam 35% \u00b7 Homework objectives 15% \u00b7 Pie progress 10% \u00b7 Quizzes 10%'), h('p', {class: 'small'}, 'Those weights add up to 105%, exactly as the syllabus lists them. Confirm the real split in Canvas.'),
      h('p', {class: 'muted small'}, 'A = 90 to 100. The final is cumulative and on campus (Brooksville). Its grade can replace your lowest test or a missed test. There are no make-up tests. Quizzes before each test allow handwritten notes. Tests allow only a TI-30XIIS calculator and scrap paper. No notes, except the approved formula sheets printed from the Canvas modules. ALEKS homework is due before each class.')),
    h('h2', {}, 'Class by class'));
  D.plan.forEach(p => {
    const d = dateOf(p.d), isT = /^(TEST|FINAL)/.test(p.t), left = dayDiff(d);
    out.append(h('section', {class: 'card' + (isT ? '' : '')},
      h('div', {class: 'row'}, h('span', {class: 'tag'}, `${p.d} ${WD[d.getDay()]}`), h('span', {class: 'small muted'}, left >= 0 ? left + ' days' : 'past')),
      h('b', {}, p.t), p.s.length ? h('div', {class: 'row gap'}, ...p.s.map(sec => h('button', {class: 'btn', onclick: () => lessonGate(sec, () => go('quiz', {run: {sec}}))}, 'Practice ' + sec))) : (/^(TEST|FINAL)|review|overview/i.test(p.t) ? null : h('span', {class: 'small muted'}, 'coming soon'))));
  });
  out.append(h('p', {class: 'muted small'}, 'Source: the course schedule in your syllabus. It says the schedule is subject to change.'));
  return out;
}

// ---------- stacked fractions: turns 12\u00b7x/3 or (P \u2212 2L)/2 into numerator-over-denominator ----------
function mathFmt(input) {
  const s = String(input), out = [], alnum = /[A-Za-z0-9.\u00b7]/;
  const okNum = t => /^[0-9.]+(?:\u00b7[A-Za-z0-9]+)?[A-Za-z]?$/.test(t) || /^[A-Za-z]$/.test(t), okDen = t => /^[0-9.]+$/.test(t) || /^[A-Za-z]$/.test(t);
  const frac = (n, d) => h('span', {class: 'frac'}, h('span', {class: 'num'}, n), h('span', {class: 'den'}, d));
  let buf = '';
  for (let i = 0; i < s.length; i++) {
    const ch = s[i];
    if (ch === '{') { const e = s.indexOf('}', i), body = e > i ? s.slice(i + 1, e) : '', k = body.indexOf('/'); if (k > 0) { if (buf) out.push(buf); buf = ''; out.push(frac(body.slice(0, k), body.slice(k + 1))); i = e; continue; } }
    if (ch === '\u00bd') { if (buf) out.push(buf); buf = ''; out.push(frac('1', '2')); continue; }
    if (ch !== '/') { buf += ch; continue; }
    let ns, num;
    if (buf.endsWith(')')) {
      let d = 0, j = buf.length - 1;
      for (; j >= 0; j--) { if (buf[j] === ')') d++; else if (buf[j] === '(') { d--; if (d === 0) break; } }
      if (j < 0) { buf += ch; continue; }
      ns = j; num = buf.slice(j + 1, -1);
    } else {
      let j = buf.length; while (j > 0 && alnum.test(buf[j - 1])) j--;
      ns = j; num = buf.slice(j); if (!okNum(num)) { buf += ch; continue; }
    }
    let de, den;
    if (s[i + 1] === '(') {
      let d = 0, j = i + 1;
      for (; j < s.length; j++) { if (s[j] === '(') d++; else if (s[j] === ')') { d--; if (d === 0) break; } }
      if (j >= s.length) { buf += ch; continue; }
      den = s.slice(i + 2, j); de = j;
    } else {
      let j = i + 1; while (j < s.length && /[A-Za-z0-9.]/.test(s[j])) j++;
      den = s.slice(i + 1, j); if (!okDen(den)) { buf += ch; continue; }
      de = j - 1;
    }
    if (buf.slice(0, ns)) out.push(buf.slice(0, ns));
    out.push(frac(num, den)); buf = ''; i = de;
  }
  if (buf) out.push(buf);
  return out;
}
window.mathFmt = mathFmt;

// ---------- LESSON PICTURES ----------
const SVGNS = 'http://www.w3.org/2000/svg';
const sv = (n, a = {}, ...k) => { const e = document.createElementNS(SVGNS, n); for (const [x, v] of Object.entries(a)) e.setAttribute(x, v); k.forEach(c => e.append(c)); return e; };
const svt = (x, y, s, a = {}) => { const t = sv('text', Object.assign({x, y, 'text-anchor': 'middle', 'font-size': 12, fill: 'var(--muted)'}, a)); t.textContent = s; return t; };
function lineSvg(ivs, o = {}) {
  const lo = o.lo == null ? -10 : o.lo, hi = o.hi == null ? 10 : o.hi, y0 = o.y || 60, X = v => 20 + (v - lo) * (380 / (hi - lo));
  const svg = sv('svg', {viewBox: '0 0 420 ' + (o.h || 110), role: 'img', 'aria-label': o.label || 'Number line'});
  svg.append(sv('line', {x1: 4, y1: y0, x2: 416, y2: y0, stroke: 'var(--muted)', 'stroke-width': 1.5}));
  for (let v = lo; v <= hi; v++) { svg.append(sv('line', {x1: X(v), y1: y0 - 6, x2: X(v), y2: y0 + 6, stroke: 'var(--muted)'})); if (v % 2 === 0) svg.append(svt(X(v), y0 + 24, String(v).replace('-', '\u2212'))); }
  ivs.forEach(r => {
    const a = r.lo == null ? 4 : X(+r.lo), b = r.hi == null ? 416 : X(+r.hi);
    svg.append(sv('line', {x1: a, y1: y0, x2: b, y2: y0, stroke: '#0a6c8f', 'stroke-width': 8}));
    if (r.lo == null) svg.append(sv('path', {d: `M8 ${y0} l12 -9 v18 z`, fill: '#0a6c8f'}));
    if (r.hi == null) svg.append(sv('path', {d: `M412 ${y0} l-12 -9 v18 z`, fill: '#0a6c8f'}));
    if (r.lo != null) svg.append(sv('circle', {cx: a, cy: y0, r: 7, fill: r.lc ? '#0a6c8f' : 'var(--surface)', stroke: '#0a6c8f', 'stroke-width': 3}));
    if (r.hi != null) svg.append(sv('circle', {cx: b, cy: y0, r: 7, fill: r.hc ? '#0a6c8f' : 'var(--surface)', stroke: '#0a6c8f', 'stroke-width': 3}));
  });
  if (o.extra) o.extra(svg, X, y0);
  return h('div', {class: 'diagram'}, svg);
}
const ivRange = ivs => { const m = Math.max(6, ...ivs.flatMap(r => [r.lo, r.hi]).filter(v => v != null).map(v => Math.abs(+v) + 2)); const e = Math.min(10, Math.ceil(m / 2) * 2); return {lo: -e, hi: e}; };
function balDemo(b) {
  const box = h('div', {class: 'stack'});
  const e0 = {L: {x: new Q(b.eq.a), c: new Q(b.eq.b)}, R: {x: new Q(b.eq.c), c: new Q(b.eq.d)}};
  const states = [e0], notes = ['Start']; let cur = e0;
  b.ops.forEach(([op, tg, n]) => {
    const e = cp(cur), N = new Q(n), sg = new Q(op === 'add' ? 1 : -1); let note;
    if (op === 'add' || op === 'sub') { const key = tg === 'num' ? 'c' : 'x'; e.L[key] = e.L[key].add(N.mul(sg)); e.R[key] = e.R[key].add(N.mul(sg)); note = `${op === 'add' ? 'Add' : 'Subtract'} ${n}${tg === 'num' ? '' : 'x'} on both sides`; }
    else { const f = op === 'mul' ? (a => a.mul(N)) : (a => a.div(N)); e.L.x = f(e.L.x); e.L.c = f(e.L.c); e.R.x = f(e.R.x); e.R.c = f(e.R.c); note = `${op === 'mul' ? 'Multiply' : 'Divide'} both sides by ${n}`; }
    states.push(e); notes.push(note); cur = e;
  });
  let k = 0;
  function draw() {
    const e = states[k];
    box.replaceChildren(h('div', {class: 'eqn'}, FM(eqText(e))), h('div', {class: 'pans'}, h('div', {class: 'pan'}, h('b', {class: 'small muted'}, 'Left side'), tilesFor(e.L.x, e.L.c)), h('div', {class: 'pan'}, h('b', {class: 'small muted'}, 'Right side'), tilesFor(e.R.x, e.R.c))));
    if (k > 0) box.append(h('p', {class: 'muted'}, 'You just did: ' + notes[k] + '.'));
    if (k < b.ops.length) box.append(h('button', {class: 'btn primary', id: 'bdemo', onclick: () => { k++; draw(); }}, 'Next move: ' + notes[k + 1]));
    else box.append(h('section', {class: 'card fb good'}, h('b', {}, 'x = ' + solved(e))));
  }
  draw(); return box;
}
// ---------- COORDINATE PLANE: pictures for lessons and the slope / line labs ----------
const gcdJ = (a, b) => b ? gcdJ(b, a % b) : Math.abs(a);
const MIN_ = '\u2212', mn = v => String(v).replace('-', MIN_);
function fracTxt(n, d) {
  const g = gcdJ(n, d) || 1; n /= g; d /= g; if (d < 0) { n = -n; d = -d; }
  return (n < 0 ? MIN_ : '') + (d === 1 ? Math.abs(n) : '{' + Math.abs(n) + '/' + d + '}');
}
function lineEqText(rise, run, b) {
  const g = gcdJ(rise, run) || 1; let n = rise / g, d = run / g; if (d < 0) { n = -n; d = -d; }
  const sl = n === 0 ? '' : d === 1 ? (n === 1 ? 'x' : n === -1 ? MIN_ + 'x' : mn(n) + 'x') : fracTxt(n, d) + 'x';
  if (!sl) return 'y = ' + mn(b);
  return 'y = ' + sl + (b === 0 ? '' : (b > 0 ? ' + ' : ' ' + MIN_ + ' ') + Math.abs(b));
}
function planeSvg(o = {}) {
  const lo = o.lo == null ? -6 : o.lo, hi = o.hi == null ? 6 : o.hi, N = hi - lo, PAD = 22, W = 320, S = (W - 2 * PAD) / N;
  const X = v => PAD + (v - lo) * S, Y = v => PAD + (hi - v) * S;
  const svg = sv('svg', {viewBox: `0 0 ${W} ${W}`, role: 'img', 'aria-label': o.label || 'Coordinate plane', class: 'plane'});
  const id = 'pc' + Math.random().toString(36).slice(2, 8);
  svg.append(sv('defs', {}, sv('clipPath', {id}, sv('rect', {x: PAD, y: PAD, width: W - 2 * PAD, height: W - 2 * PAD}))));
  for (let v = lo; v <= hi; v++) if (v !== 0) {
    svg.append(sv('line', {x1: X(v), y1: PAD, x2: X(v), y2: W - PAD, stroke: 'var(--line)'}), sv('line', {x1: PAD, y1: Y(v), x2: W - PAD, y2: Y(v), stroke: 'var(--line)'}));
  }
  const layer = sv('g', {'clip-path': `url(#${id})`}); svg.append(layer);
  const far = 40;
  (o.shade || []).forEach(s => {   // {m,b,above} or {x,right}
    let poly;
    if (s.x != null) poly = s.right ? [[s.x, hi + 1], [hi + 1, hi + 1], [hi + 1, lo - 1], [s.x, lo - 1]] : [[s.x, hi + 1], [lo - 1, hi + 1], [lo - 1, lo - 1], [s.x, lo - 1]];
    else { const y0 = s.m * (lo - 1) + s.b, y1 = s.m * (hi + 1) + s.b; poly = s.above ? [[lo - 1, y0], [hi + 1, y1], [hi + 1, far], [lo - 1, far]] : [[lo - 1, y0], [hi + 1, y1], [hi + 1, -far], [lo - 1, -far]]; }
    layer.append(sv('polygon', {points: poly.map(([a, b]) => X(a) + ',' + Y(b)).join(' '), fill: s.color || '#0a6c8f', 'fill-opacity': .18}));
  });
  svg.append(sv('line', {x1: PAD, y1: Y(0), x2: W - PAD, y2: Y(0), stroke: 'var(--muted)', 'stroke-width': 2}), sv('line', {x1: X(0), y1: PAD, x2: X(0), y2: W - PAD, stroke: 'var(--muted)', 'stroke-width': 2}));
  const step = N > 14 ? 5 : N > 8 ? 2 : 1;
  for (let v = lo; v <= hi; v++) if (v !== 0 && v % step === 0) {
    svg.append(svt(X(v), Y(0) + 14, mn(v), {'font-size': 10}), svt(X(0) - 9, Y(v) + 4, mn(v), {'font-size': 10, 'text-anchor': 'end'}));
  }
  svg.append(svt(W - PAD + 8, Y(0) - 6, 'x', {fill: 'var(--ink)', 'font-style': 'italic'}), svt(X(0) + 10, PAD - 6, 'y', {fill: 'var(--ink)', 'font-style': 'italic'}));
  (o.lines || []).forEach(l => {
    const col = l.color || '#0a6c8f', at = {stroke: col, 'stroke-width': l.w || 3, 'stroke-linecap': 'round'}; if (l.dash) at['stroke-dasharray'] = '7 6';
    if (l.x != null) layer.append(sv('line', Object.assign({x1: X(l.x), y1: PAD - 4, x2: X(l.x), y2: W - PAD + 4}, at)));
    else layer.append(sv('line', Object.assign({x1: X(lo - 1), y1: Y(l.m * (lo - 1) + l.b), x2: X(hi + 1), y2: Y(l.m * (hi + 1) + l.b)}, at)));
    if (l.label) { const lx = l.lx != null ? l.lx : hi - 1.2, ly = l.x != null ? hi - 1 : l.m * lx + l.b, px = l.x != null ? l.x : lx; svg.append(svt(X(px) + (l.x != null ? 6 : 0), Y(ly) - 10, l.label, {fill: col, 'font-weight': 700, 'font-size': 12, 'text-anchor': l.x != null ? 'start' : 'middle', stroke: 'var(--surface)', 'stroke-width': 3, 'paint-order': 'stroke'})); }
  });
  if (o.tri) {   // rise / run
    const {x1, y1, x2, y2} = o.tri, dx = x2 - x1, dy = y2 - y1;
    svg.append(sv('line', {x1: X(x1), y1: Y(y1), x2: X(x2), y2: Y(y1), stroke: '#b86e00', 'stroke-width': 3, 'stroke-dasharray': '2 4', 'stroke-linecap': 'round'}), sv('line', {x1: X(x2), y1: Y(y1), x2: X(x2), y2: Y(y2), stroke: '#1d8a4c', 'stroke-width': 3, 'stroke-dasharray': '2 4', 'stroke-linecap': 'round'}));
    const halo = {stroke: 'var(--surface)', 'stroke-width': 3, 'paint-order': 'stroke', 'font-weight': 700, 'font-size': 12};
    svg.append(svt((X(x1) + X(x2)) / 2, Y(y1) + (dy > 0 ? 15 : -7), 'run ' + mn(dx), Object.assign({fill: '#b86e00'}, halo)), svt(X(x2) + (dx > 0 ? 6 : -6), (Y(y1) + Y(y2)) / 2 + 4, 'rise ' + mn(dy), Object.assign({fill: '#1d8a4c', 'text-anchor': dx > 0 ? 'start' : 'end'}, halo)));
  }
  (o.pts || []).forEach(p => {
    svg.append(sv('circle', {cx: X(p.x), cy: Y(p.y), r: 5, fill: p.open ? 'var(--surface)' : (p.color || '#0a6c8f'), stroke: p.color || '#0a6c8f', 'stroke-width': 2.5}));
    if (p.label) svg.append(svt(X(p.x) + (p.dx == null ? 9 : p.dx), Y(p.y) + (p.dy == null ? -9 : p.dy), p.label, {fill: 'var(--ink)', 'font-weight': 700, 'font-size': 12, 'text-anchor': (p.dx || 9) < 0 ? 'end' : 'start', stroke: 'var(--surface)', 'stroke-width': 3, 'paint-order': 'stroke'}));
  });
  return svg;
}
const planeBox = svg => h('div', {class: 'diagram planebox'}, svg);

// Tap two lattice points: see the rise, the run and the slope. Optional challenge: make a target slope.
function slopePlay(o = {}) {
  const lo = -6, hi = 6, PAD = 22, W = 320, S = (W - 2 * PAD) / (hi - lo), box = h('div', {class: 'stack'}), P = [];
  let target = o.challenge ? pickTarget() : null, msg = '';
  function pickTarget() { const t = [[2, 1], [-2, 1], [1, 2], [-1, 2], [3, 2], [-3, 2], [2, 3], [-2, 3], [1, 1], [-1, 1], [3, 1], [-3, 1], [0, 1]]; return t[Math.floor(Math.random() * t.length)]; }
  function draw() {
    const a = P[0], b = P[1]; let slopeLine = null, tri = null;
    if (a && b && (a.x !== b.x || a.y !== b.y)) { tri = {x1: a.x, y1: a.y, x2: b.x, y2: b.y}; if (a.x !== b.x) slopeLine = {m: (b.y - a.y) / (b.x - a.x), b: a.y - (b.y - a.y) / (b.x - a.x) * a.x}; }
    const svg = planeSvg({lo, hi, pts: P.map((p, i) => ({x: p.x, y: p.y, label: `(${mn(p.x)}, ${mn(p.y)})`, dx: p.x > 2 ? -9 : 9, dy: i ? 18 : -9, color: i ? '#b3362d' : '#0a6c8f'})), lines: slopeLine ? [slopeLine] : (a && b && a.x === b.x && a.y !== b.y ? [{x: a.x}] : []), tri, label: 'Tap two points on the grid'});
    // big invisible tap targets on every lattice point
    for (let i = lo; i <= hi; i++) for (let j = lo; j <= hi; j++) {
      const t = sv('rect', {x: PAD + (i - lo) * S - S / 2, y: PAD + (hi - j) * S - S / 2, width: S, height: S, fill: 'transparent', 'data-pt': i + ',' + j, style: 'cursor:pointer'});
      t.addEventListener('click', () => { if (P.length >= 2) P.length = 0; P.push({x: i, y: j}); msg = ''; draw(); });
      svg.append(t);
    }
    let read;
    if (!a) read = h('p', {class: 'muted'}, 'Tap any point on the grid for the first point.');
    else if (!b) read = h('p', {class: 'muted'}, 'Now tap a second point.');
    else if (a.x === b.x && a.y === b.y) read = h('p', {class: 'muted'}, 'Those are the same point. Tap a different second point.');
    else {
      const dy = b.y - a.y, dx = b.x - a.x;
      const par = v => v < 0 ? `(${mn(v)})` : String(v);
      read = h('div', {class: 'eqbox', id: 'sread'}, dx === 0 ? 'Run = 0, so the slope is undefined (a vertical line)' : FM(`slope = rise/run = ${par(dy)}/${par(dx)} = ${fracTxt(dy, dx)}`));
    }
    box.replaceChildren(...[o.challenge && h('section', {class: 'card'}, h('p', {class: 'muted small'}, 'Challenge'), h('p', {class: 'qtext'}, FM(`Tap two points so the slope is ${target[0] === 0 ? '0' : fracTxt(target[0], target[1]).replace('{', '').replace('}', '')}`))),
      planeBox(svg), read,
      o.challenge && b && (a.x !== b.x || a.y !== b.y) && h('button', {class: 'btn primary', id: 'schk', onclick: () => { const dy = b.y - a.y, dx = b.x - a.x; msg = (dx !== 0 && dy * target[1] === target[0] * dx) ? 'ok' : 'no'; draw(); }}, 'Check'),
      msg === 'ok' && h('section', {class: 'card fb good'}, h('b', {}, 'Yes. That line has the slope you were asked for.'), h('p', {}, 'Any two points on the line give the same slope. Try a different pair.')),
      msg === 'no' && h('section', {class: 'card fb bad'}, h('b', {}, 'Not that slope.'), h('p', {}, 'Slope = rise over run. The rise is how far up or down you go from the first point; the run is how far right. Try moving the second point.')),
      h('div', {class: 'row gap'}, h('button', {class: 'btn', onclick: () => { P.length = 0; msg = ''; draw(); }}, 'Clear'), o.challenge && h('button', {class: 'btn', id: 'snew', onclick: () => { target = pickTarget(); P.length = 0; msg = ''; draw(); }}, 'New target'))].filter(Boolean));
  }
  draw(); return box;
}

// Line builder: set rise, run and the y-intercept with big steppers. Optional challenge: match a dashed target line.
function mbPlay(o = {}) {
  const box = h('div', {class: 'stack'}); let st = {rise: o.rise != null ? o.rise : 1, run: o.run || 1, b: o.b || 0}, target = o.challenge ? newT() : null, msg = '';
  function newT() { const runs = [1, 1, 2, 3], run = runs[Math.floor(Math.random() * 4)], rise = Math.floor(Math.random() * 7) - 3, b = Math.floor(Math.random() * 9) - 4; return {rise, run, b}; }
  const val = s => s.rise / s.run;
  const stepper = (label, key, lo, hi, tip) => h('div', {class: 'lstep'}, h('span', {class: 'small muted'}, label),
    h('button', {class: 'btn', 'aria-label': label + ' down', onclick: () => { if (st[key] > lo) { st[key]--; msg = ''; draw(); } }}, '\u2212'), h('b', {class: 'stepval'}, mn(st[key])), h('button', {class: 'btn', 'aria-label': label + ' up', onclick: () => { if (st[key] < hi) { st[key]++; msg = ''; draw(); } }}, '+'));
  function draw() {
    const m = val(st), lines = [];
    if (target) lines.push({m: val(target), b: target.b, color: '#8a8f98', dash: true, w: 3});
    lines.push({m, b: st.b});
    const tp = target ? [-2, 3].map(x => ({x, y: val(target) * x + target.b})).filter(p => Math.abs(p.y) <= 6 && Number.isInteger(p.y)) : [];
    box.replaceChildren(...[o.challenge && h('section', {class: 'card'}, h('p', {class: 'muted small'}, 'Challenge'), h('p', {class: 'qtext'}, 'Build the blue line so it lies right on top of the dashed gray line.')),
      h('div', {class: 'eqbox', id: 'mbeq'}, FM(lineEqText(st.rise, st.run, st.b))),
      h('p', {class: 'muted small center'}, FM(`slope = rise/run = ${st.rise < 0 ? '(' + mn(st.rise) + ')' : st.rise}/${st.run}`)),
      planeBox(planeSvg({lines, pts: tp.map(p => ({x: p.x, y: p.y, color: '#8a8f98', label: `(${mn(p.x)}, ${mn(p.y)})`, dx: 9})), label: 'Your line and the target line'})),
      h('div', {class: 'steppers'}, stepper('rise', 'rise', -6, 6), stepper('run', 'run', 1, 6), stepper('y-intercept b', 'b', -6, 6)),
      o.challenge && h('button', {class: 'btn primary', id: 'mbchk', onclick: () => { msg = (st.rise * target.run === target.rise * st.run && st.b === target.b) ? 'ok' : 'no'; draw(); }}, 'Check'),
      msg === 'ok' && h('section', {class: 'card fb good'}, h('b', {}, 'They match.'), h('p', {}, FM('The target was ' + lineEqText(target.rise, target.run, target.b) + '. The slope tells you how it leans and b tells you where it crosses the y-axis.'))),
      msg === 'no' && h('section', {class: 'card fb bad'}, h('b', {}, 'Not on top of it yet.'), h('p', {}, st.b !== target.b ? 'Check where the dashed line crosses the y-axis, and set b to that y value.' : 'The crossing point is right. Now match the lean: how far does the dashed line rise for each run?')),
      o.challenge && h('button', {class: 'btn', id: 'mbnew', onclick: () => { target = newT(); st = {rise: 1, run: 1, b: 0}; msg = ''; draw(); }}, 'New target')].filter(Boolean));
  }
  draw(); return box;
}

// Systems lab: tap two points for line 1, two more for line 2, and see where they cross (or why they do not).
function sysPlay(o = {}) {
  const lo = -6, hi = 6, PAD = 22, W = 320, S = (W - 2 * PAD) / (hi - lo), box = h('div', {class: 'stack'}), P = [];
  let target = o.challenge ? newTarget() : null, msg = '';
  function newTarget() { const x = Math.floor(Math.random() * 9) - 4, y = Math.floor(Math.random() * 9) - 4; return {x, y}; }
  const stdOf = (p, q) => { let A = q.y - p.y, B = p.x - q.x, C = A * p.x + B * p.y; const g = gcdJ(gcdJ(A, B), C) || 1; A /= g; B /= g; C /= g; if (A < 0 || (A === 0 && B < 0)) { A = -A; B = -B; C = -C; } return {A, B, C}; };
  const eqTxt = e => { let s = ''; if (e.A) s += (e.A === 1 ? '' : e.A === -1 ? MIN_ : mn(e.A)) + 'x'; if (e.B) s += (s ? (e.B > 0 ? ' + ' : ' ' + MIN_ + ' ') : (e.B < 0 ? MIN_ : '')) + (Math.abs(e.B) === 1 ? '' : Math.abs(e.B)) + 'y'; return s + ' = ' + mn(e.C); };
  const lineOf = e => e.B === 0 ? {x: e.C / e.A} : {m: -e.A / e.B, b: e.C / e.B};
  function draw() {
    const e1 = P.length >= 2 && (P[0].x !== P[1].x || P[0].y !== P[1].y) ? stdOf(P[0], P[1]) : null, e2 = P.length >= 4 && (P[2].x !== P[3].x || P[2].y !== P[3].y) ? stdOf(P[2], P[3]) : null;
    const lines = []; if (e1) lines.push(Object.assign(lineOf(e1), {color: '#0a6c8f'})); if (e2) lines.push(Object.assign(lineOf(e2), {color: '#b3362d'}));
    let hit = null, read = null;
    if (e1 && e2) {
      const det = e1.A * e2.B - e2.A * e1.B;
      if (det !== 0) { const xn = e1.C * e2.B - e2.C * e1.B, yn = e1.A * e2.C - e2.A * e1.C; hit = {x: xn / det, y: yn / det, xt: fracTxt(xn, det), yt: fracTxt(yn, det)}; read = `They cross at (${hit.xt}, ${hit.yt}). That pair is the solution of the system.`; }
      else read = (e1.A === e2.A && e1.B === e2.B && e1.C === e2.C) ? 'Same line: every point on it is a solution (infinitely many solutions).' : 'Parallel lines: they never cross, so there is no solution.';
    }
    const svg = planeSvg({lo, hi, lines, pts: [...P.map((p, i) => ({x: p.x, y: p.y, color: i < 2 ? '#0a6c8f' : '#b3362d'})), ...(hit && Math.abs(hit.x) <= 6 && Math.abs(hit.y) <= 6 ? [{x: hit.x, y: hit.y, color: '#1d8a4c', label: `(${hit.xt}, ${hit.yt})`.replace(/[{}]/g, ''), dx: hit.x > 2 ? -9 : 9, dy: -12}] : [])], label: 'Two lines and where they cross'});
    for (let i = lo; i <= hi; i++) for (let j = lo; j <= hi; j++) {
      const t = sv('rect', {x: PAD + (i - lo) * S - S / 2, y: PAD + (hi - j) * S - S / 2, width: S, height: S, fill: 'transparent', 'data-pt': i + ',' + j, style: 'cursor:pointer'});
      t.addEventListener('click', () => { if (P.length >= 4) P.length = 0; P.push({x: i, y: j}); msg = ''; draw(); }); svg.append(t);
    }
    const step = P.length < 2 ? 'Tap two points for line 1 (blue).' : P.length < 4 ? 'Now tap two points for line 2 (red).' : '';
    box.replaceChildren(...[o.challenge && h('section', {class: 'card'}, h('p', {class: 'muted small'}, 'Challenge'), h('p', {class: 'qtext'}, `Make two lines that cross at (${mn(target.x)}, ${mn(target.y)}).`)),
      planeBox(svg), step && h('p', {class: 'muted'}, step),
      (e1 || e2) && h('div', {class: 'eqbox', id: 'syseq'}, [e1 && 'Line 1:  ' + eqTxt(e1), e2 && 'Line 2:  ' + eqTxt(e2)].filter(Boolean).join('\n')),
      read && h('p', {id: 'sysread'}, read),
      o.challenge && e1 && e2 && h('button', {class: 'btn primary', id: 'syschk', onclick: () => { msg = hit && hit.x === target.x && hit.y === target.y ? 'ok' : 'no'; draw(); }}, 'Check'),
      msg === 'ok' && h('section', {class: 'card fb good'}, h('b', {}, 'They cross exactly there.'), h('p', {}, 'Both equations are true at that point, so it is the solution of the system.')),
      msg === 'no' && h('section', {class: 'card fb bad'}, h('b', {}, 'Not at that point.'), h('p', {}, 'Both lines must pass through the target point. Tap points that are on the same line as the target.')),
      h('div', {class: 'row gap'}, h('button', {class: 'btn', onclick: () => { P.length = 0; msg = ''; draw(); }}, 'Clear'), o.challenge && h('button', {class: 'btn', id: 'sysnew', onclick: () => { target = newTarget(); P.length = 0; msg = ''; draw(); }}, 'New target'))].filter(Boolean));
  }
  draw(); return box;
}

// Inequality lab: set the boundary line and the symbol, then tap points to test whether they are solutions.
function ineqPlay(o = {}) {
  const lo = -6, hi = 6, PAD = 22, W = 320, S = (W - 2 * PAD) / (hi - lo), box = h('div', {class: 'stack'}), tested = [];
  let st = {rise: o.rise != null ? o.rise : 1, run: o.run || 1, b: o.b != null ? o.b : 0, op: o.op || '<'};
  const stepper = (label, key, a, z) => h('div', {class: 'lstep'}, h('span', {class: 'small muted'}, label), h('button', {class: 'btn', 'aria-label': label + ' down', onclick: () => { if (st[key] > a) { st[key]--; tested.length = 0; draw(); } }}, '\u2212'), h('b', {class: 'stepval'}, mn(st[key])), h('button', {class: 'btn', 'aria-label': label + ' up', onclick: () => { if (st[key] < z) { st[key]++; tested.length = 0; draw(); } }}, '+'));
  const holdsAt = (x, y) => { const v = y - (st.rise / st.run * x + st.b), e = 1e-9; return st.op === '<' ? v < -e : st.op === '\u2264' ? v <= e : st.op === '>' ? v > e : v >= -e; };
  function draw() {
    const m = st.rise / st.run, solid = st.op === '\u2264' || st.op === '\u2265', above = st.op === '>' || st.op === '\u2265';
    const svg = planeSvg({lo, hi, shade: [{m, b: st.b, above}], lines: [{m, b: st.b, dash: !solid}], pts: tested.map(p => ({x: p.x, y: p.y, color: holdsAt(p.x, p.y) ? '#1d8a4c' : '#b3362d', label: holdsAt(p.x, p.y) ? '\u2713' : '\u2717', dx: 8, dy: -8})), label: 'Boundary line and shaded region'});
    for (let i = lo; i <= hi; i++) for (let j = lo; j <= hi; j++) {
      const t = sv('rect', {x: PAD + (i - lo) * S - S / 2, y: PAD + (hi - j) * S - S / 2, width: S, height: S, fill: 'transparent', 'data-pt': i + ',' + j, style: 'cursor:pointer'});
      t.addEventListener('click', () => { tested.push({x: i, y: j}); if (tested.length > 6) tested.shift(); draw(); }); svg.append(t);
    }
    const last = tested[tested.length - 1];
    box.replaceChildren(h('div', {class: 'eqbox', id: 'iqeq'}, FM(lineEqText(st.rise, st.run, st.b).replace('y = ', 'y ' + st.op + ' '))),
      h('div', {class: 'seg', id: 'iqops'}, ['<', '\u2264', '>', '\u2265'].map(op => h('button', {'aria-pressed': String(st.op === op), onclick: () => { st.op = op; tested.length = 0; draw(); }}, op))),
      planeBox(svg),
      h('p', {class: 'muted', id: 'iqread'}, last ? `(${mn(last.x)}, ${mn(last.y)}) ${holdsAt(last.x, last.y) ? 'IS' : 'is NOT'} a solution.` : 'Tap any point to test it. Green means it is a solution; red means it is not.'),
      h('p', {class: 'muted small'}, `${solid ? 'Solid' : 'Dashed'} boundary (${solid ? 'points on the line count' : 'points on the line do not count'}). Shaded ${above ? 'above' : 'below'} the line.`),
      h('div', {class: 'steppers'}, stepper('rise', 'rise', -6, 6), stepper('run', 'run', 1, 6), stepper('y-intercept b', 'b', -6, 6)));
  }
  draw(); return box;
}

window.DIAGRAMS = {
  balance: balDemo,
  plane: b => planeBox(planeSvg(b)),
  slopeplay: b => slopePlay(b),
  mbplay: b => mbPlay(b),
  sysplay: b => sysPlay(b),
  ineqplay: b => ineqPlay(b),
  numberline: b => lineSvg(b.iv, Object.assign(ivRange(b.iv), {label: b.cap || 'Number line'})),
  abs: b => {
    const a = b.a, iv = b.kind2 === 'lt' ? [{lo: String(-a), hi: String(a), lc: false, hc: false}] : [{lo: null, hi: String(-a), lc: false, hc: false}, {lo: String(a), hi: null, lc: false, hc: false}];
    return lineSvg(iv, {lo: -8, hi: 8, h: 120, label: b.cap, extra: (svg, X, y0) => {
      [-a, a].forEach(v => { svg.append(sv('line', {x1: X(0), y1: y0 - 28, x2: X(v), y2: y0 - 28, stroke: '#b3362d', 'stroke-width': 2})); svg.append(sv('line', {x1: X(v), y1: y0 - 34, x2: X(v), y2: y0 - 22, stroke: '#b3362d', 'stroke-width': 2})); svg.append(svt((X(0) + X(v)) / 2, y0 - 36, a + ' units', {fill: '#b3362d'})); });
      svg.append(sv('circle', {cx: X(0), cy: y0, r: 4, fill: 'var(--ink)'})); svg.append(svt(X(0), y0 + 40, '0', {fill: 'var(--ink)', 'font-weight': 600}));
    }});
  },
  flip: () => {
    const svg = sv('svg', {viewBox: '0 0 420 190', role: 'img', 'aria-label': 'Multiplying by negative one flips the number line'}), X = v => 210 + v * 30;
    [[40, 'top'], [140, 'bottom']].forEach(([y]) => { svg.append(sv('line', {x1: 20, y1: y, x2: 400, y2: y, stroke: 'var(--muted)', 'stroke-width': 1.5})); for (let v = -6; v <= 6; v++) svg.append(sv('line', {x1: X(v), y1: y - 5, x2: X(v), y2: y + 5, stroke: 'var(--muted)'})); });
    const pts = [[2, '#0a6c8f', 40], [5, '#b3362d', 40], [-2, '#0a6c8f', 140], [-5, '#b3362d', 140]];
    svg.append(sv('line', {x1: X(2), y1: 48, x2: X(-2), y2: 132, stroke: '#0a6c8f', 'stroke-dasharray': '4 4'})); svg.append(sv('line', {x1: X(5), y1: 48, x2: X(-5), y2: 132, stroke: '#b3362d', 'stroke-dasharray': '4 4'}));
    pts.forEach(([v, c, y]) => { svg.append(sv('circle', {cx: X(v), cy: y, r: 8, fill: c})); svg.append(svt(X(v), y - 14, String(v).replace('-', '\u2212'), {fill: 'var(--ink)', 'font-weight': 600, 'font-size': 14})); });
    svg.append(svt(210, 12, '2 is left of 5, so 2 < 5', {fill: 'var(--ink)'})); svg.append(svt(210, 92, 'multiply both by \u22121', {fill: 'var(--muted)'}));
    svg.append(svt(210, 178, '\u22122 is RIGHT of \u22125, so \u22122 > \u22125 (the sign flips)', {fill: 'var(--ink)'}));
    return h('div', {class: 'diagram'}, svg);
  },
};
window.practiceFor = l => go('quiz', {run: {sec: l.sec}});
window.learnExtras = () => [h('h2', {}, 'Quick review'), h('button', {class: 'tile wide', onclick: () => go('cards')}, h('b', {}, 'Concept cards'), h('span', {}, `${D.concepts.length} flip cards with a worked example on each`)), h('button', {class: 'tile wide', onclick: () => go('labs')}, h('b', {}, 'Labs'), h('span', {}, 'Balance tiles and the number-line builder'))];

// ---------- boot ----------
document.querySelectorAll('#tabs button').forEach(b => b.addEventListener('click', () => { lab = null; run = null; csess = null; les = null; go(b.dataset.v); }));
function start(d) {
  if (d && d.view) ui.view = d.view;
  const hv = location.hash.slice(1); if (['plan', 'learn', 'quiz', 'labs', 'teach', 'home'].includes(hv)) ui.view = hv;
  render();
}
if (window.claude?.hot?.ready) window.claude.hot.ready(start); else start({});
