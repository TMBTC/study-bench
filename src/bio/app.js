// Biology 1005 study app. Phone first. All content comes from verified.json (inlined by build.py).
'use strict';
const D = window.DATA;
const CHAPTERS = {1: 'Process of Science', 2: 'Chemistry of Life', 3: 'Cell Structure and Function', 4: 'Nutrition, Enzymes, and Metabolism', 5: 'Energy and Photosynthesis', 6: 'Dietary Energy and Cellular Respiration'};
const CH_LIST = Object.keys(CHAPTERS).map(Number);
const KEY = 'bio1005.v1';

// ---------- small helpers ----------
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
const $ = (s, r = document) => r.querySelector(s);
const today = () => new Date().toISOString().slice(0, 10);
const shuffle = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const hash = s => { let x = 5381; for (const c of s) x = ((x << 5) + x + c.charCodeAt(0)) | 0; return (x >>> 0).toString(36); };
const cite = o => `Ch ${o.ch || ''}${o.ch ? ', ' : ''}p. ${o.pg}`.replace(/^Ch , /, '');
function source(o, ch) {
  return h('p', {class: 'source'}, h('span', {class: 'tag'}, `Ch ${ch || o.ch}, p. ${o.pg}`), o.ex ? ' \u201c' + o.ex + '\u2026\u201d' : '');
}

// ---------- persistence ----------
let S = {cards: {}, q: {}, days: [], osm: [], trans: {}, sort: {}, order: {}, teach: {}, tot: {a: 0, r: 0}};
let storageOK = true;
try { const raw = localStorage.getItem(KEY); if (raw) S = Object.assign(S, JSON.parse(raw)); } catch (e) { storageOK = false; }
function save() {
  const t = today(); if (!S.days.includes(t)) S.days.push(t);
  try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) { storageOK = false; }
}
D.Q.forEach(x => x.id = 'q' + hash(x.ch + x.q));
D.F.forEach(x => x.id = 'f' + hash(x.ch + x.t));
function streak() {
  let n = 0; const d = new Date();
  const has = x => S.days.includes(x.toISOString().slice(0, 10));
  if (!has(d)) d.setDate(d.getDate() - 1);
  while (has(d)) { n++; d.setDate(d.getDate() - 1); }
  return n;
}

// ---------- view state ----------
let ui = {view: 'home', sub: null};
const root = $('#app');
function go(view, sub) { ui = {view, sub: sub || null}; window.scrollTo(0, 0); render(); }
function render() {
  const v = {home: vHome, learn: vLearn, gate: vGate, cards: vCards, quiz: vQuiz, labs: vLabs, teach: vTeach, plan: vPlan}[ui.view];
  root.replaceChildren(v());   // build first, then swap: a view may call render() itself while building
  const cur = ({cards: 'quiz', gate: 'quiz'})[ui.view] || ui.view;
  document.querySelectorAll('#tabs button').forEach(b => b.setAttribute('aria-current', b.dataset.v === cur ? 'page' : 'false'));
  try { window.claude?.hot?.snapshot(() => ({view: ui.view})); } catch (e) {}
}

// ---------- progress maths ----------
function chStats(ch) {
  const qs = D.Q.filter(x => x.ch === ch), fs = D.F.filter(x => x.ch === ch);
  const qDone = qs.filter(x => S.q[x.id] && S.q[x.id].last).length;
  const fDone = fs.filter(x => S.cards[x.id] && S.cards[x.id].box >= 3).length;
  const total = qs.length + fs.length;
  return {qs: qs.length, fs: fs.length, qDone, fDone, pct: total ? Math.round(100 * (qDone + fDone) / total) : 0};
}
function dueCards(ch) {
  const t = today();
  return D.F.filter(x => (!ch || x.ch === ch) && (!S.cards[x.id] || S.cards[x.id].due <= t));
}


// ---------- COURSE SCHEDULE (from the class schedule handout, Spring 2027) ----------
const CLASS_START = '2027-01-11';
const SCHEDULE = [
  {ch: [1], topic: 'Process of Science', due: '2027-01-17'},
  {ch: [2], topic: 'Chemistry of Life', due: '2027-01-24'},
  {ch: [3], topic: 'Cell Structure and Function', due: '2027-01-30', exam: 1},
  {ch: [4], topic: 'Nutrition, Enzymes, and Metabolism', due: '2027-01-31'},
  {ch: [5], topic: 'Energy and Photosynthesis', due: '2027-02-07'},
  {ch: [6], topic: 'Dietary Energy and Cellular Respiration', due: '2027-02-14', exam: 2},
  {ch: [7], topic: 'DNA Structure and Replication', due: '2027-02-21'},
  {ch: [8], topic: 'Genes to Proteins', due: '2027-02-28'},
  {ch: [10], topic: 'Cell Division and Cancer', due: '2027-03-07', exam: 3},
  {ch: [11], topic: 'Simple Inheritance and Meiosis', due: '2027-03-14'},
  {ch: [12], topic: 'Complex Inheritance', due: '2027-03-28', exam: 4},
  {ch: [13], topic: 'Natural Selection and Adaptation', due: '2027-04-03'},
  {ch: [14], topic: 'Nonadaptive Evolution and Speciation', due: '2027-04-03'},
  {ch: [15], topic: 'Evidence for Evolution', due: '2027-04-04', exam: 5},
  {ch: [16, 17], topic: 'Life on Earth and Prokaryotic Diversity', due: '2027-04-11'},
  {ch: [17, 18], topic: 'Prokaryotic and Eukaryotic Diversity', due: '2027-04-18', exam: 6},
];
// Exam coverage: Exams 5 and 6 are stated on the handout. Exams 1-4 are placed on the schedule row where they appear (inferred).
const EXAMS = {
  1: {ch: [1, 2, 3], date: '2027-01-30'}, 2: {ch: [4, 5, 6], date: '2027-02-14'}, 3: {ch: [7, 8, 10], date: '2027-03-07'},
  4: {ch: [11, 12], date: '2027-03-28'}, 5: {ch: [13, 14, 15], date: '2027-04-04'}, 6: {ch: [16, 17, 18], date: '2027-04-28'},
};
const dayDiff = iso => { const [y, m, d] = iso.split('-').map(Number); const t = new Date(); t.setHours(0, 0, 0, 0); return Math.round((new Date(y, m - 1, d) - t) / 864e5); };
const fmtDate = iso => { const [y, m, d] = iso.split('-').map(Number); return new Date(y, m - 1, d).toLocaleDateString(undefined, {month: 'short', day: 'numeric'}); };
const ready = ch => !!CHAPTERS[ch];
function nextExam() { for (const [n, e] of Object.entries(EXAMS)) if (dayDiff(e.date) >= 0) return {n: +n, ...e}; return null; }
function examMastery(e) {
  const r = e.ch.filter(ready); if (!r.length) return null;
  return Math.round(r.reduce((a, c) => a + chStats(c).pct, 0) / r.length);
}
function vPlan() {
  const ne = nextExam(), toStart = dayDiff(CLASS_START);
  const out = h('div', {class: 'stack'}, h('button', {class: 'linkbtn', onclick: () => go('home')}, '\u2190 Home'), h('h1', {}, 'Course plan'),
    h('p', {class: 'muted'}, toStart > 0 ? `Class starts ${fmtDate(CLASS_START)}, in ${toStart} days. Time to get ahead.` : 'Class is underway.'));
  if (ne) {
    const left = dayDiff(ne.date), rd = ne.ch.filter(ready), m = examMastery(ne);
    out.append(h('section', {class: 'card'}, h('span', {class: 'tag'}, `Exam ${ne.n} \u00b7 due ${fmtDate(ne.date)}`),
      h('h3', {}, `${left} days to go`), h('p', {class: 'muted'}, `Chapters ${ne.ch.join(', ')}`),
      m != null && h('div', {class: 'bar'}, h('i', {style: `width:${m}%`})),
      h('p', {class: 'small muted'}, rd.length === ne.ch.length ? `${m}% mastered across the exam chapters. Aim for 90% or more.` : `Chapters ${ne.ch.filter(c => !ready(c)).join(', ')} are not in the app yet.`)));
    if (rd.length) {
      const todo = rd.reduce((a, c) => a + (chStats(c).qs + chStats(c).fs) - (chStats(c).qDone + chStats(c).fDone), 0);
      const perDay = Math.max(1, Math.ceil(todo / Math.max(1, Math.min(left, 14))));
      out.append(h('section', {class: 'card'}, h('b', {}, 'Suggested pace'), h('p', {}, todo ? `About ${perDay} new questions or cards a day finishes the loaded chapters within ${Math.min(left, 14)} days.` : 'You have been through every loaded item. Keep reviewing misses and retake the practice test.')));
    }
  }
  out.append(h('h2', {}, 'Weekly schedule'));
  SCHEDULE.forEach(w => {
    const left = dayDiff(w.due), rd = w.ch.every(ready);
    out.append(h('section', {class: 'card'},
      h('div', {class: 'row'}, h('span', {class: 'tag'}, 'Ch ' + w.ch.join(' & ')), h('span', {class: 'small ' + (left < 0 ? 'muted' : left <= 3 ? 'right-text' : 'muted')}, `due ${fmtDate(w.due)}` + (left >= 0 ? ` \u00b7 ${left}d` : ''))),
      h('b', {}, w.topic),
      h('div', {class: 'row'}, h('span', {class: 'small muted'}, 'Quiz, adaptive quiz, homework'),
        rd ? h('button', {class: 'btn', onclick: () => lessonGate(w.ch[0], () => go('quiz', {ch: w.ch[0], auto: true}))}, 'Study') : h('span', {class: 'tag'}, 'coming soon')),
      w.exam && h('p', {class: 'small'}, `Exam ${w.exam}: chapters ${EXAMS[w.exam].ch.join(', ')}, ${fmtDate(EXAMS[w.exam].date)}`)));
  });
  out.append(h('p', {class: 'muted small'}, 'Chapter 9 is not on your schedule. Exam chapters for Exams 1 to 4 are inferred from where each exam sits on the handout. Check your syllabus for the final word. Due dates are at 11:59 PM.'));
  return out;
}

// ---------- HOME ----------
function vHome() {
  const acc = S.tot.a ? Math.round(100 * S.tot.r / S.tot.a) : null;
  const missed = D.Q.filter(x => S.q[x.id] && S.q[x.id].last === 0).length;
  const el = h('div', {class: 'stack'},
    h('header', {class: 'hero'},
      h('p', {class: 'eyebrow'}, 'BSC 1005 \u00b7 Introduction to Biology'),
      h('h1', {}, 'Biology'),
      h('p', {class: 'muted'}, 'Every question and card cites the page it came from. Chapters ' + CH_LIST[0] + '\u2013' + CH_LIST[CH_LIST.length - 1] + ' are loaded.')),
    nextExamCard(),
    nextLessonCard(),
    h('div', {class: 'stats'},
      stat(streak(), 'day streak'), stat(acc == null ? '\u2014' : acc + '%', 'answered right'), stat(dueCards().length, 'cards due')),
    h('h2', {}, 'Chapters'),
    ...CH_LIST.map(ch => {
      const s = chStats(ch);
      return h('section', {class: 'card'},
        h('div', {class: 'row'}, h('span', {class: 'tag'}, 'Chapter ' + ch), h('span', {class: 'muted small'}, s.pct + '% mastered')),
        h('h3', {}, CHAPTERS[ch]),
        h('div', {class: 'bar', role: 'img', 'aria-label': s.pct + ' percent mastered'}, h('i', {style: `width:${s.pct}%`})),
        h('p', {class: 'muted small'}, `${s.qs} questions \u00b7 ${s.fs} flashcards \u00b7 ${s.qDone} questions answered \u00b7 ${s.fDone} cards learned`),
        chButtons(ch));
    }),
    h('h2', {}, 'Jump in'),
    h('div', {class: 'grid2'},
      h('button', {class: 'tile', onclick: () => go('quiz', {mode: 'test'})}, h('b', {}, 'Practice test'), h('span', {}, '20 mixed, finished chapters only')),
      h('button', {class: 'tile', onclick: () => go('quiz', {mode: 'misses'})}, h('b', {}, 'Review misses'), h('span', {}, missed + ' to fix')),
      h('button', {class: 'tile', onclick: () => go('labs')}, h('b', {}, 'Labs'), h('span', {}, 'Drag, sort, and try things')),
      h('button', {class: 'tile', onclick: () => go('teach')}, h('b', {}, 'Teach it'), h('span', {}, 'Explain it to a friend'))),
    h('p', {class: 'muted small'}, storageOK ? 'Progress saves on this device in this browser.' : 'This browser blocked saving, so progress will reset when you close the page.'));
  return el;
}
function nextLessonCard() {
  const nx = nextLesson(); if (!nx) return null;
  return h('button', {class: 'tile wide examcard', onclick: () => openLesson(nx.id)}, h('span', {class: 'eyebrow'}, lessonStarted(nx.id) ? 'Continue learning' : 'Start here'), h('b', {}, nx.title), h('span', {}, nx.goal));
}
function chButtons(ch) {
  const ls = LES().filter(l => l.ch === ch), first = ls.find(l => !lessonDone(l.id)) || ls[0], all = ls.length && ls.every(l => lessonDone(l.id));
  return h('div', {class: 'row gap'}, first && h('button', {class: 'btn' + (all ? '' : ' primary'), onclick: () => all ? go('learn') : openLesson(first.id)}, all ? 'Lessons done' : 'Learn it'),
    h('button', {class: 'btn' + (all || !first ? ' primary' : ''), onclick: () => lessonGate(ch, () => go('quiz', {ch, auto: true}))}, 'Quiz'));
}
function nextExamCard() {
  const ne = nextExam(); if (!ne) return null;
  const left = dayDiff(ne.date), m = examMastery(ne), toStart = dayDiff(CLASS_START);
  return h('button', {class: 'tile wide examcard', onclick: () => go('plan')},
    h('span', {class: 'eyebrow'}, toStart > 0 ? `Class starts in ${toStart} days` : 'Next exam'),
    h('b', {}, `Exam ${ne.n}: ${left} days away`),
    h('span', {}, `Chapters ${ne.ch.join(', ')} \u00b7 ${m == null ? 'not loaded yet' : m + '% mastered'} \u00b7 tap for the full plan`));
}
function stat(n, label) { return h('div', {class: 'stat'}, h('b', {}, String(n)), h('span', {}, label)); }

// ---------- CARDS ----------
let cardSess = null;
function vCards() {
  const sub = ui.sub || {};
  if (!cardSess || sub.ch !== cardSess.ch || sub.fresh) {
    const ch = sub.ch || 0;
    let q = dueCards(ch);
    q = shuffle(q).sort((a, b) => ((S.cards[a.id] || {}).box || 0) - ((S.cards[b.id] || {}).box || 0)).slice(0, 15);
    cardSess = {ch, queue: q, flipped: false, done: 0, total: q.length};
    ui.sub = {ch};
  }
  const s = cardSess;
  const picker = h('div', {class: 'seg'}, [0, ...CH_LIST].map(c => h('button', {
    'aria-pressed': String(c === s.ch), onclick: () => { cardSess = null; ui.sub = {ch: c}; render(); }
  }, c ? 'Ch ' + c : 'All')));
  if (!s.queue.length) {
    return h('div', {class: 'stack'}, h('button', {class: 'linkbtn', onclick: () => go('quiz')}, '\u2190 Practice'), h('h1', {}, 'Flashcards'), picker,
      h('section', {class: 'card center'}, h('h3', {}, s.total ? 'Session done' : 'Nothing due'),
        h('p', {class: 'muted'}, s.total ? `You went through ${s.total} cards. Missed cards come back sooner.` : 'Every card here is scheduled for later. Try a quiz or a lab.'),
        h('button', {class: 'btn primary', onclick: () => { cardSess = null; ui.sub = {ch: s.ch, fresh: true}; render(); }}, 'Check again')));
  }
  const c = s.queue[0];
  const front = h('button', {class: 'flash', onclick: () => { s.flipped = !s.flipped; render(); }, 'aria-label': 'Flip card'},
    h('span', {class: 'tag'}, `Ch ${c.ch}, p. ${c.pg}`),
    h('span', {class: 'flash-text'}, s.flipped ? c.d : c.t),
    h('span', {class: 'muted small'}, s.flipped ? 'Tap to see the term' : 'Tap to flip'));
  const out = h('div', {class: 'stack'}, h('button', {class: 'linkbtn', onclick: () => go('quiz')}, '\u2190 Practice'), h('h1', {}, 'Flashcards'), picker,
    h('p', {class: 'muted small'}, `${s.done} of ${s.total} done`), front);
  if (s.flipped) {
    out.append(source(c), h('div', {class: 'row gap'},
      h('button', {class: 'btn bad', onclick: () => grade(c, false)}, 'Missed it'),
      h('button', {class: 'btn good', onclick: () => grade(c, true)}, 'Got it')));
  }
  return out;
}
function grade(c, ok) {
  const st = S.cards[c.id] || {box: 0, due: today()};
  const days = [0, 0, 1, 3, 7, 14];
  st.box = ok ? Math.min(5, st.box + 1) : 1;
  const d = new Date(); d.setDate(d.getDate() + days[st.box]); st.due = d.toISOString().slice(0, 10);
  S.cards[c.id] = st; save();
  const s = cardSess; s.queue.shift();
  if (ok) s.done++; else s.queue.push(c);
  s.flipped = false; render();
}

// ---------- QUIZ ----------
let run = null;
function vQuiz() {
  if (ui.sub && (ui.sub.auto || ui.sub.mode) && !run) startQuiz(ui.sub);
  if (!run) return quizMenu();
  return run.finished ? quizResults() : quizQuestion();
}
function quizMenu() {
  const note = toast; toast = '';
  return h('div', {class: 'stack'}, h('h1', {}, 'Practice'), note && h('section', {class: 'card fb good'}, note),
    h('p', {class: 'muted'}, 'Chapter quizzes show the answer and the book page right after each question. The practice test waits until the end, like a real exam.'),
    h('button', {class: 'tile wide', onclick: () => go('cards')}, h('b', {}, 'Flashcards'), h('span', {}, `${dueCards().length} cards due \u00b7 missed cards come back sooner`)),
    ...CH_LIST.map(ch => h('button', {class: 'tile wide', onclick: () => lessonGate(ch, () => go('quiz', {ch, auto: true}))}, h('b', {}, `Chapter ${ch} quiz`), h('span', {}, CHAPTERS[ch] + ' \u00b7 10 questions \u00b7 ' + (LES().filter(l => l.ch === ch).every(l => lessonDone(l.id)) ? 'lessons done' : 'lessons not finished')))),
    h('button', {class: 'tile wide', onclick: () => startQuiz({mode: 'test'})}, h('b', {}, 'Practice test'), h('span', {}, CH_LIST.some(learnedCh) && !CH_LIST.every(learnedCh) ? `20 mixed questions from the ${CH_LIST.filter(learnedCh).length} of ${CH_LIST.length} chapters you have finished \u00b7 graded at the end` : CH_LIST.every(learnedCh) ? '20 mixed questions \u00b7 graded at the end' : 'No chapter finished yet, so this uses every chapter \u00b7 graded at the end')),
    CH_LIST.some(learnedCh) && !CH_LIST.every(learnedCh) && h('button', {class: 'linkbtn', id: 'testall', onclick: () => startQuiz({mode: 'test', all: true})}, 'Include the chapters I have not finished'),
    h('button', {class: 'tile wide', onclick: () => startQuiz({mode: 'misses'})}, h('b', {}, 'Review misses'), h('span', {}, 'Questions you got wrong last time')));
}
const learnedCh = ch => { const ls = LES().filter(l => l.ch === ch); return !ls.length || ls.every(l => lessonDone(l.id)); };
function startQuiz(o) {
  let pool, n = 10, test = false, title;
  if (o.mode === 'test') { const got = D.Q.filter(x => learnedCh(x.ch)); pool = (o.all || !got.length) ? D.Q : got; n = 20; test = true; title = 'Practice test'; }
  else if (o.mode === 'misses') { pool = D.Q.filter(x => S.q[x.id] && S.q[x.id].last === 0); n = 10; title = 'Review misses'; }
  else { pool = D.Q.filter(x => x.ch === o.ch); title = `Chapter ${o.ch} quiz`; }
  pool = shuffle(pool).slice(0, n);
  run = {title, test, o, items: pool.map(x => ({x, opts: shuffle([x.a, ...x.d]), pick: null})), i: 0, finished: false};
  ui.sub = null;
  if (!pool.length) { run = null; alert_('Nothing to review yet. Take a quiz first.'); }
  render();
}
let toast = '';
function alert_(m) { toast = m; }
function quizQuestion() {
  const it = run.items[run.i], x = it.x, answered = it.pick != null;
  const el = h('div', {class: 'stack'},
    h('div', {class: 'row'}, h('span', {class: 'tag'}, run.title), h('span', {class: 'muted small'}, `${run.i + 1} / ${run.items.length}`)),
    h('div', {class: 'bar'}, h('i', {style: `width:${100 * run.i / run.items.length}%`})),
    h('h2', {class: 'q'}, x.q),
    h('div', {class: 'opts'}, it.opts.map((o, k) => {
      let cls = 'opt';
      if (answered && !run.test) { if (o === x.a) cls += ' right'; else if (k === it.pick) cls += ' wrong'; }
      else if (answered && k === it.pick) cls += ' picked';
      return h('button', {class: cls, disabled: answered && !run.test ? '' : null, onclick: () => pickAns(k)}, o);
    })));
  if (answered && !run.test) {
    const ok = it.opts[it.pick] === x.a;
    el.append(h('section', {class: 'card fb ' + (ok ? 'good' : 'bad')}, h('b', {}, ok ? 'Correct' : 'Not quite'), h('p', {}, ok ? x.why : `The answer is: ${x.a}. ${x.why}`), source(x)));
  }
  if (answered) el.append(h('button', {class: 'btn primary', onclick: nextQ}, run.i + 1 === run.items.length ? 'See results' : 'Next'));
  return el;
}
function pickAns(k) {
  const it = run.items[run.i];
  if (run.test) { it.pick = k; render(); return; }
  if (it.pick != null) return;
  it.pick = k; record(it); render();
}
function record(it) {
  const ok = it.opts[it.pick] === it.x.a;
  const s = S.q[it.x.id] || {seen: 0, right: 0, last: null};
  s.seen++; if (ok) s.right++; s.last = ok ? 1 : 0; S.q[it.x.id] = s;
  S.tot.a++; if (ok) S.tot.r++; save();
}
function nextQ() {
  if (run.test) record(run.items[run.i]);
  if (run.i + 1 >= run.items.length) run.finished = true; else run.i++;
  render();
}
function quizResults() {
  const right = run.items.filter(it => it.opts[it.pick] === it.x.a).length, n = run.items.length;
  const wrong = run.items.filter(it => it.opts[it.pick] !== it.x.a);
  const pct = Math.round(100 * right / n);
  return h('div', {class: 'stack'}, h('h1', {}, run.title), h('section', {class: 'card center'},
    h('p', {class: 'big'}, `${right} / ${n}`), h('p', {class: 'muted'}, `${pct}%` + (pct === 100 ? ' \u2014 clean sweep' : pct >= 90 ? ' \u2014 A range' : ' \u2014 keep going'))),
    wrong.length ? h('h2', {}, 'Review what you missed') : h('p', {}, 'No misses.'),
    ...wrong.map(it => h('section', {class: 'card'}, h('b', {}, it.x.q), h('p', {class: 'right-text'}, 'Answer: ' + it.x.a), h('p', {class: 'muted'}, it.x.why), source(it.x))),
    h('div', {class: 'row gap'}, h('button', {class: 'btn', onclick: () => { run = null; render(); }}, 'Menu'),
      h('button', {class: 'btn primary', onclick: () => { const t = run.title, run0 = run; run = null; startQuiz(run0.o || (t.startsWith('Chapter') ? {ch: +t.split(' ')[1]} : t === 'Practice test' ? {mode: 'test'} : {mode: 'misses'})); }}, 'Go again')));
}

// ---------- LABS ----------
let lab = null;
function vLabs() {
  if (lab === 'order') return labOrder();
  if (lab === 'sort') { if (sortSetId !== 'cells') { sortSetId = 'cells'; sortS = null; } return labSort(); }
  if (lab && lab.startsWith('sort:')) { if (sortSetId !== lab.slice(5)) { sortSetId = lab.slice(5); sortS = null; } return labSort(); }
  if (lab === 'trans') return labTrans();
  if (lab === 'osm') return labOsm();
  if (lab === 'ph') return labPh();
  const back = null;
  const tile = (id, t, d) => h('button', {class: 'tile wide', onclick: () => { lab = id; render(); }}, h('b', {}, t), h('span', {}, d));
  return h('div', {class: 'stack'}, h('h1', {}, 'Labs'), h('p', {class: 'muted'}, 'Try things, get it wrong, see why. Each result shows the book page behind it.'),
    tile('osm', 'Osmosis bench', 'Put a cell in a solution and see what happens'),
    tile('sort', 'Sort the cell parts', 'Drag each part to prokaryotic, both, or eukaryotic'),
    ...(D.SORTS || []).map(x => tile('sort:' + x.id, x.title, `Chapter ${x.ch}: drag each item to the right bin`)),
    tile('trans', 'Cross the membrane', 'Pick the route each molecule takes'),
    tile('order', 'Put it in order', 'Scientific process, penicillin, protein shipping, enzymes, food to cell'),
    tile('ph', 'pH dial', 'Move the dial and watch the acid and base side'));
}
function labHead(t, sub) {
  return h('div', {class: 'stack'}, h('button', {class: 'linkbtn', onclick: () => { lab = null; render(); }}, '\u2190 All labs'), h('h1', {}, t), sub && h('p', {class: 'muted'}, sub));
}

// generic pointer drag: calls onDrop(el, targetEl) when released over a [data-drop]; tap calls onTap(el)
function dragify(el, onDrop, onTap, hoverCls) {
  el.style.touchAction = 'none';
  el.addEventListener('pointerdown', ev => {
    if (ev.button > 0) return;
    const sx = ev.clientX, sy = ev.clientY; let ghost = null, last = null, moved = false;
    el.setPointerCapture(ev.pointerId);
    const move = e => {
      if (!moved && Math.hypot(e.clientX - sx, e.clientY - sy) < 8) return;
      if (!moved) {
        moved = true; ghost = el.cloneNode(true); ghost.classList.add('ghost');
        ghost.style.width = el.offsetWidth + 'px'; document.body.append(ghost); el.classList.add('lifted');
      }
      ghost.style.left = (e.clientX - el.offsetWidth / 2) + 'px'; ghost.style.top = (e.clientY - 24) + 'px';
      if (e.clientY < 90) window.scrollBy(0, -14); else if (e.clientY > window.innerHeight - 120) window.scrollBy(0, 14);
      const t = document.elementFromPoint(e.clientX, e.clientY)?.closest('[data-drop]');
      if (t !== last) { last?.classList.remove(hoverCls); t?.classList.add(hoverCls); last = t; }
    };
    const up = e => {
      el.removeEventListener('pointermove', move); el.removeEventListener('pointerup', up); el.removeEventListener('pointercancel', up);
      ghost?.remove(); el.classList.remove('lifted'); last?.classList.remove(hoverCls);
      if (moved) { const t = document.elementFromPoint(e.clientX, e.clientY)?.closest('[data-drop]'); if (t && e.type === 'pointerup') onDrop(el, t); }
      else onTap(el);
    };
    el.addEventListener('pointermove', move); el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
  });
}

// ---- Sort lab
let sortS = null, sortSetId = 'cells';
const sortSet = () => sortSetId === 'cells' ? Object.assign({title: 'Sort the cell parts', intro: 'Drag a part onto a bin, or tap a part and then tap a bin. Wrong drops bounce back.'}, D.SORT_CELLS) : (D.SORTS || []).find(x => x.id === sortSetId);
function labSort() {
  const B = sortSet();
  if (!sortS) sortS = {pool: shuffle(B.items.map((_, i) => i)), placed: {}, sel: null, tries: 0, msg: null};
  const s = sortS;
  const out = labHead(B.title, (B.intro ? B.intro + ' ' : '') + 'Drag onto a bin, or tap an item and then tap a bin. Wrong drops bounce back.');
  const chips = h('div', {class: 'pool'}, s.pool.map(i => {
    const c = h('div', {class: 'chip' + (s.sel === i ? ' sel' : ''), 'data-i': i}, B.items[i].t);
    dragify(c, (el, t) => place(i, +t.dataset.drop), () => { s.sel = s.sel === i ? null : i; render(); }, 'over');
    return c;
  }));
  out.append(chips);
  const bins = h('div', {class: 'bins'});
  B.bins.forEach((name, b) => {
    bins.append(h('div', {class: 'bin', 'data-drop': b, onclick: () => { if (s.sel != null) place(s.sel, b); }},
      h('b', {}, name), h('div', {class: 'placed'}, Object.entries(s.placed).filter(([, v]) => v === b).map(([i]) => h('span', {class: 'chip done'}, B.items[i].t)))));
  });
  out.append(bins);
  if (s.msg) out.append(h('section', {class: 'card fb ' + s.msg.k}, h('b', {}, s.msg.title), h('p', {}, s.msg.text), s.msg.src && source(s.msg.src, 3)));
  if (!s.pool.length) {
    out.append(h('section', {class: 'card center'}, h('b', {}, 'All sorted'), h('p', {class: 'muted'}, `${s.tries} wrong drop${s.tries === 1 ? '' : 's'}.`),
      h('button', {class: 'btn primary', onclick: () => { sortS = null; render(); }}, 'Shuffle and redo')));
  }
  return out;
}
function place(i, b) {
  const s = sortS, it = sortSet().items[i];
  if (it.b === b) {
    s.placed[i] = b; s.pool = s.pool.filter(x => x !== i); s.sel = null;
    s.msg = {k: 'good', title: it.t + ' \u2014 correct', text: it.why, src: it};
  } else {
    s.tries++; s.sel = null;
    s.msg = {k: 'bad', title: 'Not that bin', text: 'Think about which cell types have this. Try another bin.'};
  }
  render();
}

// ---- Transport lab
let trS = null;
function labTrans() {
  const T = D.TRANSPORT;
  if (!trS) trS = {order: shuffle(T.items.map((_, i) => i)), i: 0, msg: null, wrong: 0};
  const s = trS, out = labHead('Cross the membrane', 'Choose the route each molecule takes across the cell membrane.');
  if (s.i >= s.order.length) {
    return h('div', {class: 'stack'}, out, h('section', {class: 'card center'}, h('b', {}, 'All routes found'), h('p', {class: 'muted'}, `${s.wrong} wrong guess${s.wrong === 1 ? '' : 'es'}.`),
      h('button', {class: 'btn primary', onclick: () => { trS = null; render(); }}, 'Go again')));
  }
  const it = T.items[s.order[s.i]];
  out.append(h('section', {class: 'card center'}, h('p', {class: 'muted small'}, `${s.i + 1} of ${s.order.length}`), h('h2', {}, it.t)),
    h('div', {class: 'opts'}, T.routes.map((r, k) => h('button', {class: 'opt', onclick: () => {
      if (k === it.r) { s.msg = {k: 'good', title: 'Right route', text: it.why, src: it, done: true}; }
      else { s.wrong++; s.msg = {k: 'bad', title: 'Not that route', text: 'Think about size, charge, and whether the substance moves down or up its gradient. Try again.'}; }
      render();
    }}, r))));
  if (s.msg) {
    out.append(h('section', {class: 'card fb ' + s.msg.k}, h('b', {}, s.msg.title), h('p', {}, s.msg.text), s.msg.done && source(s.msg.src, 3)));
    if (s.msg.done) out.append(h('button', {class: 'btn primary', onclick: () => { s.i++; s.msg = null; render(); }}, 'Next molecule'));
  }
  return out;
}

// ---- Osmosis lab
let osm = {cell: 'human', sol: null};
function labOsm() {
  const O = D.OSMOSIS, out = labHead('Osmosis bench', 'Pick a cell, then a solution. Try all nine combinations.');
  const seen = new Set(S.osm);
  const shortC = {human: 'Human cell', bact: 'Bacterium', bactpen: 'Bacterium + penicillin'};
  const shortS = {hypo: 'Hypotonic', iso: 'Isotonic', hyper: 'Hypertonic'};
  out.append(h('div', {class: 'seg'}, O.cells.map(c => h('button', {'aria-pressed': String(osm.cell === c.id), onclick: () => { osm.cell = c.id; osm.sol = null; render(); }}, shortC[c.id]))));
  out.append(h('div', {class: 'seg'}, O.sols.map(sl => h('button', {'aria-pressed': String(osm.sol === sl.id), onclick: () => {
    osm.sol = sl.id; const k = osm.cell + '|' + sl.id; if (!seen.has(k)) { S.osm.push(k); save(); } render(); }}, shortS[sl.id]))));
  const res = osm.sol ? O.out[osm.cell + '|' + osm.sol] : null;
  const size = {same: 1, swell: 1.5, shrink: 0.6, burst: 1.7}[res ? res.res : 'same'];
  const bact = osm.cell !== 'human';
  out.append(h('div', {class: 'stage ' + (osm.sol || 'none')},
    h('div', {class: 'cellbody' + (bact ? ' walled' : '') + (res && res.res === 'burst' ? ' burst' : ''), style: `--s:${size}`}, res && res.res === 'burst' ? 'POP' : bact ? 'bacterium' : 'human cell')));
  if (res) out.append(h('section', {class: 'card fb ' + (res.res === 'burst' ? 'bad' : 'good')}, h('b', {}, {same: 'Stays the same', swell: 'Swells', shrink: 'Shrivels', burst: 'Bursts'}[res.res]), h('p', {}, res.txt), source(res, 3)));
  else out.append(h('p', {class: 'muted'}, 'Choose a solution to drop the cell in.'));
  out.append(h('p', {class: 'muted small'}, 'Hypotonic: less solute outside than inside. Isotonic: the same. Hypertonic: more solute outside.'),
    h('p', {class: 'muted small'}, `Combinations tried: ${S.osm.length} of 9`));
  return out;
}

// ---- pH lab
let ph = 7;
function labPh() {
  const out = labHead('pH dial', 'More hydrogen ions means a lower pH. Move the dial and watch which side you are on.');
  const side = ph < 7 ? 'Acidic: more H+ ions than pure water' : ph > 7 ? 'Basic: fewer H+ ions than pure water' : 'Neutral: H+ and OH\u2212 are equal, like pure water';
  const slider = h('input', {type: 'range', min: 0, max: 14, step: 0.1, value: ph, id: 'phdial', 'aria-label': 'pH', oninput: e => { ph = +e.target.value; $('#phv').textContent = ph.toFixed(1); $('#phs').textContent = sideText(ph); $('#phok').textContent = blood(ph); }});
  out.append(h('section', {class: 'card center'}, h('p', {class: 'big'}, h('span', {id: 'phv'}, ph.toFixed(1))), h('p', {id: 'phs', class: 'muted'}, side),
    h('div', {class: 'phbar'}, h('i', {}), h('em', {style: 'left:' + (7.4 / 14 * 100) + '%'}, 'blood')), slider,
    h('div', {class: 'row small muted'}, h('span', {}, '0 acid'), h('span', {}, '7 neutral'), h('span', {}, '14 base'))),
    h('section', {class: 'card'}, h('b', {}, 'Challenge: set the dial to where human blood should sit.'), h('p', {id: 'phok'}, blood(ph))),
    ...D.PH_FACTS.map(f => h('div', {}, h('p', {}, f.t), source(f, 2))));
  return out;
}
const sideText = p => p < 7 ? 'Acidic: more H+ ions than pure water' : p > 7 ? 'Basic: fewer H+ ions than pure water' : 'Neutral: H+ and OH\u2212 are equal, like pure water';
const blood = p => Math.abs(p - 7.4) <= 0.15 ? 'On target. Blood is about 7.4, and small drops cause trouble.' : p < 7.4 ? 'Too acidic for blood. Raise the pH.' : 'Too basic for blood. Lower the pH.';

// ---- Order lab
let ordS = null;
function labOrder() {
  const out = labHead('Put it in order', 'Drag by the handle, or use the arrows.');
  if (!ordS) {
    ordS = {i: 0, lists: {}, res: null};
  }
  const O = D.ORDERS, o = O[ordS.i];
  const label = {sci: 'Ch 1 \u00b7 The scientific process', pen: 'Ch 3 \u00b7 How penicillin bursts a bacterium', golgi: 'Ch 3 \u00b7 Making and shipping a protein'};
  out.append(h('div', {class: 'seg col'}, O.map((x, k) => h('button', {'aria-pressed': String(k === ordS.i), onclick: () => { ordS.i = k; ordS.res = null; render(); }}, label[x.id] || x.title))));
  out.append(h('p', {class: 'muted'}, o.intro));
  if (!ordS.lists[o.id]) {
    let idx = o.steps.map((_, i) => i), tries = 0;
    do { idx = shuffle(idx); tries++; } while (idx.every((v, i) => v === i) && tries < 20);
    ordS.lists[o.id] = idx;
  }
  const idx = ordS.lists[o.id];
  const list = h('div', {class: 'olist'});
  idx.forEach((si, pos) => {
    const state = ordS.res ? (si === pos ? ' right' : ' wrong') : '';
    const handle = h('span', {class: 'handle', 'aria-hidden': 'true'}, '\u2807');
    const row = h('div', {class: 'orow' + state, 'data-si': si}, handle, h('span', {class: 'otxt'}, o.steps[si].t),
      h('span', {class: 'arrows'}, h('button', {'aria-label': 'Move up', onclick: () => mv(o, pos, -1)}, '\u25b2'), h('button', {'aria-label': 'Move down', onclick: () => mv(o, pos, 1)}, '\u25bc')));
    handle.style.touchAction = 'none';
    handle.addEventListener('pointerdown', ev => {
      list.setPointerCapture(ev.pointerId); row.classList.add('lifted');
      // Reorder the DOM live so one drag can move a step any distance; commit on release.
      const move = e => {
        if (e.clientY < 90) window.scrollBy(0, -12); else if (e.clientY > window.innerHeight - 120) window.scrollBy(0, 12);
        const rows = [...list.children];
        const target = rows.find(r => r !== row && e.clientY > r.getBoundingClientRect().top && e.clientY < r.getBoundingClientRect().bottom);
        if (!target) return;
        const at = rows.indexOf(row), to = rows.indexOf(target);
        list.insertBefore(row, to > at ? target.nextSibling : target);
      };
      const up = () => {
        list.removeEventListener('pointermove', move); list.removeEventListener('pointerup', up); list.removeEventListener('pointercancel', up);
        ordS.lists[o.id] = [...list.children].map(r => +r.dataset.si); ordS.res = null; render();
      };
      list.addEventListener('pointermove', move); list.addEventListener('pointerup', up); list.addEventListener('pointercancel', up);
    });
    list.append(row);
  });
  out.append(list, h('button', {class: 'btn primary', onclick: () => { ordS.res = idx.every((v, i) => v === i) ? 'ok' : 'no'; render(); }}, 'Check order'));
  if (ordS.res === 'ok') out.append(h('section', {class: 'card fb good'}, h('b', {}, 'Correct order'), ...o.steps.map(st => h('div', {}, source(st, o.ch)))));
  if (ordS.res === 'no') out.append(h('section', {class: 'card fb bad'}, h('b', {}, 'Not yet'), h('p', {}, 'Green rows are in the right place. Move the red ones and check again.')));
  return out;
}
function mv(o, pos, d) {
  const L = ordS.lists[o.id], t = pos + d; if (t < 0 || t >= L.length) return;
  [L[pos], L[t]] = [L[t], L[pos]]; ordS.res = null; render();
}

// ---------- TEACH ----------
let teach = {id: null, text: '', res: null, busy: false};
let samp = null; (async () => { try { samp = await window.claude?.use('sample'); } catch (e) { samp = null; } })();
function vTeach() {
  if (!teach.id) {
    return h('div', {class: 'stack'}, h('h1', {}, 'Teach it'),
      h('p', {class: 'muted'}, 'Explaining something in your own words shows what you actually know. Pick a topic, then write what you would say to a friend.'),
      ...D.TEACH.map(t => h('button', {class: 'tile wide', onclick: () => { teach = {id: t.id, text: '', res: null, busy: false}; render(); }},
        h('b', {}, t.topic), h('span', {}, `Chapter ${t.ch}` + (S.teach[t.id] ? ` \u00b7 best ${S.teach[t.id]}%` : '')))));
  }
  const t = D.TEACH.find(x => x.id === teach.id);
  const ta = h('textarea', {id: 'explain', rows: 6, placeholder: 'Explain it like you are talking to a friend\u2026', oninput: e => { teach.text = e.target.value; }}, teach.text);
  const out = h('div', {class: 'stack'}, h('button', {class: 'linkbtn', onclick: () => { teach.id = null; render(); }}, '\u2190 All topics'),
    h('h1', {}, t.topic), h('section', {class: 'card'}, h('p', {}, t.friend)), ta,
    h('button', {class: 'btn primary', disabled: teach.busy ? '' : null, onclick: () => checkTeach(t)}, teach.busy ? 'Checking\u2026' : 'Check my explanation'));
  if (teach.res) {
    const r = teach.res;
    out.append(h('section', {class: 'card'}, h('b', {}, `You covered ${r.cov.filter(Boolean).length} of ${t.points.length} key points`),
      r.tip && h('p', {}, r.tip), ...t.points.map((p, k) => h('div', {class: 'kp ' + (r.cov[k] ? 'yes' : 'no')}, h('b', {}, (r.cov[k] ? '\u2713 ' : '\u2717 ') + p.t), source(p)))),
      h('p', {class: 'muted small'}, r.how === 'claude' ? 'Checked by Claude against the sourced key points only.' : 'Checked by keyword match against the sourced key points. Keywords can miss a good answer worded differently, so compare yourself too.'));
  }
  return out;
}
async function checkTeach(t) {
  const text = teach.text.trim();
  if (text.length < 20) { teach.res = {cov: t.points.map(() => false), tip: 'Write at least a couple of sentences first.', how: 'kw'}; render(); return; }
  teach.busy = true; render();
  let res = null;
  if (samp) {
    try {
      const list = t.points.map((p, k) => `${k}: ${p.t}`).join('\n');
      const r = await samp.json(`You are grading a biology student's explanation. Judge ONLY whether the explanation covers each key point below, in the student's own words. Do not add or correct any biology beyond these points. Be generous with wording but strict about meaning.\n\nKey points:\n${list}\n\nStudent explanation:\n"""${text}"""\n\nReturn JSON only: {"covered":[true or false for each key point in order],"tip":"one short encouraging sentence naming what to add next, based only on the key points"}`, {modelTier: 'default'});
      if (Array.isArray(r.covered) && r.covered.length === t.points.length) res = {cov: r.covered.map(Boolean), tip: String(r.tip || ''), how: 'claude'};
    } catch (e) { res = null; }
  }
  if (!res) {
    const low = text.toLowerCase();
    res = {cov: t.points.map(p => p.kw.some(k => low.includes(k))), tip: '', how: 'kw'};
  }
  const pct = Math.round(100 * res.cov.filter(Boolean).length / t.points.length);
  S.teach[t.id] = Math.max(S.teach[t.id] || 0, pct); save();
  teach.res = res; teach.busy = false; render();
}

// ---------- LESSON PICTURES (only things the chapters state) ----------
const SVGNS = 'http://www.w3.org/2000/svg';
const sv = (n, a = {}, ...k) => { const e = document.createElementNS(SVGNS, n); for (const [x, v] of Object.entries(a)) e.setAttribute(x, v); k.forEach(c => e.append(c)); return e; };
const svt = (x, y, s, a = {}) => { const t = sv('text', Object.assign({x, y, 'text-anchor': 'middle', 'font-size': 12, fill: 'var(--ink)'}, a)); t.textContent = s; return t; };
function bx(svg, x, y, w, hh, s, o = {}) {
  svg.append(sv('rect', {x, y, width: w, height: hh, rx: o.rx == null ? 8 : o.rx, fill: o.fill || 'var(--tag)', stroke: o.stroke || 'var(--line)', 'stroke-width': 1.5}));
  const ls = String(s).split('\n'); ls.forEach((ln, i) => svg.append(svt(x + w / 2, y + hh / 2 + 4 + (i - (ls.length - 1) / 2) * 15, ln, {'font-size': o.fs || 13, 'font-weight': o.fw || 500, fill: o.color || 'var(--ink)'})));
}
function arr(svg, x1, y1, x2, y2, c = 'var(--muted)') {
  svg.append(sv('line', {x1, y1, x2, y2, stroke: c, 'stroke-width': 2}));
  const a = Math.atan2(y2 - y1, x2 - x1), L = 8; svg.append(sv('path', {d: `M${x2} ${y2} L${x2 - L * Math.cos(a - .5)} ${y2 - L * Math.sin(a - .5)} L${x2 - L * Math.cos(a + .5)} ${y2 - L * Math.sin(a + .5)} Z`, fill: c}));
}
const dia = (w, hh, label) => sv('svg', {viewBox: `0 0 ${w} ${hh}`, role: 'img', 'aria-label': label});
const wrapD = svg => h('div', {class: 'diagram'}, svg);
const BLUE = '#0a6c8f', RED = '#b3362d', GREEN = '#17714a', GOLD = '#f6dc82';
function flowDia(steps, label, w = 420) {
  const hs = steps.map(t => Math.max(38, 15 * String(t).split('\n').length + 14)), GAP = 16;
  const hh = hs.reduce((a, b) => a + b, 0) + GAP * (steps.length - 1) + 12, svg = dia(w, hh, label); let y = 6;
  steps.forEach((t, i) => { bx(svg, 30, y, w - 60, hs[i], t, {fs: 13}); if (i < steps.length - 1) arr(svg, w / 2, y + hs[i], w / 2, y + hs[i] + GAP); y += hs[i] + GAP; });
  return wrapD(svg);
}
window.DIAGRAMS = {
  process: () => flowDia(['1  Make observations', '2  Form a hypothesis', '3  Experiment', '4  Analyze the data', '5  Form a conclusion'], 'The scientific process'),
  experiment: () => {
    const svg = dia(420, 250, 'Control group and experimental group'); bx(svg, 60, 6, 300, 34, 'Random placement into equivalent groups', {fill: 'var(--surface)'});
    arr(svg, 130, 40, 100, 66); arr(svg, 290, 40, 320, 66);
    bx(svg, 20, 66, 180, 58, 'Control group\nno treatment\n(or a placebo)', {fill: '#e3edf4'}); bx(svg, 220, 66, 180, 58, 'Experimental group\ngets the treatment', {fill: '#fbe9e7'});
    arr(svg, 70, 124, 70, 168); arr(svg, 350, 124, 350, 168);
    svg.append(svt(210, 138, 'Independent variable:', {fill: RED, 'font-weight': 700, 'font-size': 12})); svg.append(svt(210, 153, 'the one thing that differs', {fill: RED, 'font-weight': 600, 'font-size': 12}));
    bx(svg, 20, 168, 180, 38, 'Measure the outcome', {fill: 'var(--surface)'}); bx(svg, 220, 168, 180, 38, 'Measure the outcome', {fill: 'var(--surface)'});
    svg.append(svt(210, 232, 'Dependent variable: what you measure, then compare the groups', {fill: BLUE, 'font-weight': 600, 'font-size': 12}));
    return wrapD(svg);
  },
  life5: () => {
    const names = ['Grow', 'Reproduce', 'Maintain a stable internal\nenvironment (homeostasis)', 'Sense and respond to\nthe environment', 'Obtain and use energy'], svg = dia(420, 5 * 54 + 6, 'Five properties of life');
    names.forEach((n, i) => { svg.append(sv('circle', {cx: 38, cy: 28 + i * 54, r: 15, fill: BLUE})); svg.append(svt(38, 33 + i * 54, String(i + 1), {fill: '#fff', 'font-weight': 700, 'font-size': 14})); bx(svg, 66, 8 + i * 54, 330, 40, n, {fs: 13}); });
    return wrapD(svg);
  },
  atom: () => {
    const svg = dia(420, 250, 'A carbon atom'), cx = 210, cy = 120;
    svg.append(sv('circle', {cx, cy, r: 100, fill: 'none', stroke: 'var(--line)', 'stroke-width': 2, 'stroke-dasharray': '5 5'})); svg.append(sv('circle', {cx, cy, r: 58, fill: 'none', stroke: 'var(--line)', 'stroke-width': 2, 'stroke-dasharray': '5 5'}));
    svg.append(sv('circle', {cx, cy, r: 30, fill: '#f3a79f', stroke: RED, 'stroke-width': 2})); svg.append(svt(cx, cy - 2, '6 protons', {'font-size': 11})); svg.append(svt(cx, cy + 12, '6 neutrons', {'font-size': 11}));
    [[0, -58], [0, 58]].forEach(([dx, dy]) => svg.append(sv('circle', {cx: cx + dx, cy: cy + dy, r: 7, fill: BLUE})));
    [[100, 0], [-100, 0], [71, 71], [-71, -71]].forEach(([dx, dy]) => svg.append(sv('circle', {cx: cx + dx, cy: cy + dy, r: 7, fill: BLUE})));
    svg.append(svt(cx, 14, 'outer shell: 4 electrons', {fill: BLUE, 'font-weight': 600})); svg.append(svt(cx, 240, '6 electrons in all (blue dots)', {fill: BLUE, 'font-weight': 600}));
    return wrapD(svg);
  },
  macro: () => {
    const svg = dia(420, 230, 'Four classes of organic molecules'), rows = [['Carbohydrates', 'monosaccharides', true], ['Proteins', 'amino acids', true], ['Nucleic acids', 'nucleotides', true], ['Lipids', 'not polymers\n(hydrophobic)', false]];
    svg.append(svt(120, 14, 'Class', {'font-weight': 700})); svg.append(svt(320, 14, 'Building block', {'font-weight': 700}));
    rows.forEach(([a, b, ok], i) => { const y = 24 + i * 50; bx(svg, 20, y, 200, 40, a, {fill: '#e3edf4', fw: 600}); arr(svg, 222, y + 20, 246, y + 20); bx(svg, 248, y, 152, 40, b, {fill: ok ? '#e4f4ec' : '#fbe9e7', fs: 12}); });
    return wrapD(svg);
  },
  water: () => {
    const svg = dia(420, 230, 'Two water molecules held by a hydrogen bond');
    const mol = (ox, oy) => {
      [[-34, 42], [34, 42]].forEach(([dx, dy]) => svg.append(sv('line', {x1: ox, y1: oy, x2: ox + dx, y2: oy + dy, stroke: 'var(--muted)', 'stroke-width': 4})));
      svg.append(sv('circle', {cx: ox, cy: oy, r: 28, fill: '#f3a79f', stroke: RED, 'stroke-width': 2})); svg.append(svt(ox, oy + 6, 'O', {'font-weight': 700, 'font-size': 18}));
      [[-34, 42], [34, 42]].forEach(([dx, dy]) => { svg.append(sv('circle', {cx: ox + dx, cy: oy + dy, r: 15, fill: '#cfe9f5', stroke: BLUE, 'stroke-width': 2})); svg.append(svt(ox + dx, oy + dy + 5, 'H', {'font-weight': 700})); });
    };
    mol(100, 62); mol(310, 100);
    svg.append(sv('line', {x1: 151, y1: 104, x2: 280, y2: 102, stroke: GREEN, 'stroke-width': 3, 'stroke-dasharray': '6 5'}));
    svg.append(svt(215, 126, 'hydrogen bond', {fill: GREEN, 'font-weight': 700, 'font-size': 12})); svg.append(svt(215, 141, '(weak)', {fill: GREEN, 'font-weight': 700, 'font-size': 12}));
    svg.append(svt(100, 22, 'O: slightly negative', {fill: RED, 'font-weight': 600, 'font-size': 12})); svg.append(svt(100, 166, 'H: slightly positive', {fill: BLUE, 'font-weight': 600, 'font-size': 12}));
    svg.append(svt(310, 170, 'H: slightly positive', {fill: BLUE, 'font-weight': 600, 'font-size': 12})); svg.append(svt(310, 62, 'O: slightly negative', {fill: RED, 'font-weight': 600, 'font-size': 12}));
    svg.append(svt(210, 214, 'Many weak bonds add up to a strong effect', {'font-size': 12, fill: 'var(--muted)'}));
    return wrapD(svg);
  },
  ph: () => {
    const svg = dia(420, 130, 'The pH scale from 0 to 14'), X = v => 20 + v * (380 / 14), g = sv('linearGradient', {id: 'phg'});
    [[0, '#e0554f'], [.35, '#f2c744'], [.5, '#6cc08b'], [.75, '#4a8fd8'], [1, '#6a4fc0']].forEach(([o, c]) => g.append(sv('stop', {offset: o, 'stop-color': c}))); svg.append(sv('defs', {}, g));
    svg.append(sv('rect', {x: 20, y: 46, width: 380, height: 22, rx: 11, fill: 'url(#phg)'}));
    [0, 7, 14].forEach(v => { svg.append(sv('line', {x1: X(v), y1: 68, x2: X(v), y2: 78, stroke: 'var(--ink)', 'stroke-width': 2})); svg.append(svt(X(v), 94, String(v), {'font-weight': 700, 'font-size': 14})); });
    svg.append(svt(X(1.8), 112, 'acidic: more H+', {fill: RED, 'font-weight': 600})); svg.append(svt(X(7), 112, 'neutral: pure water', {fill: GREEN, 'font-weight': 600})); svg.append(svt(X(12.2), 112, 'basic: fewer H+', {fill: BLUE, 'font-weight': 600}));
    svg.append(sv('path', {d: `M${X(7.4)} 42 l-7 -12 h14 z`, fill: 'var(--ink)'})); svg.append(svt(X(7.4), 24, 'human blood \u2248 7.4', {'font-weight': 700}));
    return wrapD(svg);
  },
  bilayer: () => {
    const svg = dia(420, 250, 'The phospholipid bilayer'); svg.append(svt(210, 16, 'water outside', {fill: BLUE, 'font-weight': 600})); svg.append(svt(210, 242, 'water inside the cell', {fill: BLUE, 'font-weight': 600}));
    for (let i = 0; i < 8; i++) { const x = 34 + i * 44; svg.append(sv('circle', {cx: x, cy: 50, r: 13, fill: '#cfe9f5', stroke: BLUE, 'stroke-width': 2})); svg.append(sv('line', {x1: x - 5, y1: 63, x2: x - 5, y2: 108, stroke: GOLD, 'stroke-width': 4})); svg.append(sv('line', {x1: x + 5, y1: 63, x2: x + 5, y2: 108, stroke: GOLD, 'stroke-width': 4}));
      svg.append(sv('circle', {cx: x, cy: 200, r: 13, fill: '#cfe9f5', stroke: BLUE, 'stroke-width': 2})); svg.append(sv('line', {x1: x - 5, y1: 187, x2: x - 5, y2: 142, stroke: GOLD, 'stroke-width': 4})); svg.append(sv('line', {x1: x + 5, y1: 187, x2: x + 5, y2: 142, stroke: GOLD, 'stroke-width': 4})); }
    svg.append(sv('rect', {x: 166, y: 78, width: 60, height: 94, rx: 14, fill: '#e4f4ec', stroke: GREEN, 'stroke-width': 2, 'fill-opacity': .85})); svg.append(svt(196, 128, 'protein', {fill: GREEN, 'font-weight': 700}));
    svg.append(svt(412, 54, 'heads', {'text-anchor': 'end', fill: BLUE, 'font-size': 11, 'font-weight': 600})); svg.append(svt(412, 128, 'tails', {'text-anchor': 'end', fill: '#9a7b00', 'font-size': 11, 'font-weight': 600}));
    svg.append(svt(20, 128, 'hydrophobic tails cluster inside', {'text-anchor': 'start', 'font-size': 10, fill: 'var(--muted)'}));
    return wrapD(svg);
  },
  cells: () => {
    const svg = dia(420, 250, 'A prokaryotic cell beside a eukaryotic cell');
    svg.append(svt(105, 16, 'Prokaryotic', {'font-weight': 700})); svg.append(svt(315, 16, 'Eukaryotic', {'font-weight': 700}));
    svg.append(sv('rect', {x: 25, y: 30, width: 160, height: 150, rx: 40, fill: 'none', stroke: '#9a7b00', 'stroke-width': 5})); svg.append(sv('rect', {x: 34, y: 39, width: 142, height: 132, rx: 34, fill: '#e4f4ec', stroke: GREEN, 'stroke-width': 2}));
    svg.append(sv('path', {d: 'M70 105 q10 -25 20 0 t20 0 t20 0', fill: 'none', stroke: RED, 'stroke-width': 3})); [[60, 70], [140, 80], [150, 140], [65, 140]].forEach(([x, y]) => svg.append(sv('circle', {cx: x, cy: y, r: 4, fill: BLUE})));
    svg.append(sv('circle', {cx: 315, cy: 105, r: 78, fill: '#e4f4ec', stroke: GREEN, 'stroke-width': 3})); svg.append(sv('circle', {cx: 315, cy: 95, r: 30, fill: '#f6e8d0', stroke: '#9a7b00', 'stroke-width': 3, 'stroke-dasharray': '3 2'})); svg.append(sv('path', {d: 'M297 95 q8 -18 16 0 t16 0', fill: 'none', stroke: RED, 'stroke-width': 3}));
    [[270, 150], [355, 150], [285, 60]].forEach(([x, y]) => svg.append(sv('ellipse', {cx: x, cy: y, rx: 15, ry: 9, fill: '#cfe9f5', stroke: BLUE, 'stroke-width': 2}))); [[255, 105], [372, 100], [335, 155]].forEach(([x, y]) => svg.append(sv('circle', {cx: x, cy: y, r: 4, fill: BLUE})));
    svg.append(svt(105, 196, 'cell wall (outside)', {'font-size': 11})); svg.append(svt(105, 210, 'DNA floats in the cytoplasm', {fill: RED, 'font-size': 11})); svg.append(svt(105, 224, 'no membrane-bound organelles', {'font-size': 11}));
    svg.append(svt(315, 196, 'DNA inside a nucleus', {fill: RED, 'font-size': 11})); svg.append(svt(315, 210, 'membrane-bound organelles', {'font-size': 11})); svg.append(svt(210, 244, 'Both: cell membrane, cytoplasm, ribosomes (blue dots), DNA', {'font-size': 11, fill: BLUE, 'font-weight': 600}));
    return wrapD(svg);
  },
  osmosis: () => {
    const svg = dia(420, 230, 'Osmosis in three solutions'), cols = [['Hypotonic', 'less solute outside', 'water flows IN', 1.15, 'in'], ['Isotonic', 'same solute', 'no net movement', 1, 'both'], ['Hypertonic', 'more solute outside', 'water flows OUT', .78, 'out']];
    cols.forEach(([n, sub, res, sc, dir], i) => { const cx = 70 + i * 140;
      svg.append(sv('rect', {x: cx - 62, y: 30, width: 124, height: 130, rx: 10, fill: ['#cfe9f5', '#e3edf4', '#e6d8f0'][i], stroke: 'var(--line)'})); svg.append(svt(cx, 18, n, {'font-weight': 700, 'font-size': 14}));
      svg.append(sv('ellipse', {cx, cy: 95, rx: 30 * sc, ry: 30 * sc, fill: '#e4f4ec', stroke: GREEN, 'stroke-width': 3}));
      if (dir === 'in' || dir === 'both') { arr(svg, cx - 56, 60, cx - 36 * sc, 78, BLUE); arr(svg, cx + 56, 130, cx + 36 * sc, 112, BLUE); }
      if (dir === 'out' || dir === 'both') { arr(svg, cx - 24 * sc, 118, cx - 54, 142, RED); arr(svg, cx + 24 * sc, 72, cx + 54, 48, RED); }
      svg.append(svt(cx, 180, sub, {'font-size': 11, fill: 'var(--muted)'})); svg.append(svt(cx, 198, res, {'font-weight': 700, 'font-size': 12})); });
    svg.append(svt(210, 222, 'Water moves toward the side with MORE solute', {fill: BLUE, 'font-weight': 700, 'font-size': 12}));
    return wrapD(svg);
  },
  food4: () => flowDia(['1  Macronutrients in the diet\n(carbohydrates, proteins, fats, nucleic acids)', '2  Digestion releases small subunits\n(sugars, amino acids, fatty acids, nucleotides)', '3  Subunits are absorbed and carried\nby the circulation to the cells', '4  Cells assemble new macromolecules\n(glycogen, proteins, membranes, DNA and RNA)'], 'From food to cell'),
  enzyme: () => {
    const svg = dia(420, 240, 'An enzyme binding a substrate and releasing products'), GOLD2 = '#e0a526';
    const enz = (cx, notch) => { svg.append(sv('ellipse', {cx, cy: 150, rx: 52, ry: 30, fill: BLUE})); svg.append(sv('rect', {x: cx - notch / 2, y: 118, width: notch, height: 20, rx: 4, fill: 'var(--surface)'})); svg.append(svt(cx, 190, 'enzyme', {fill: BLUE, 'font-weight': 700})); };
    const sub = (cx, y, gap, bond) => { svg.append(sv('rect', {x: cx - 13 - gap / 2, y, width: 13, height: 18, rx: 3, fill: GOLD2})); svg.append(sv('rect', {x: cx + gap / 2, y, width: 13, height: 18, rx: 3, fill: GOLD2})); if (bond) svg.append(sv('line', {x1: cx - gap / 2, y1: y + 9, x2: cx + gap / 2, y2: y + 9, stroke: bond, 'stroke-width': 3})); };
    enz(70, 40); sub(70, 70, 0, 'var(--ink)'); arr(svg, 70, 92, 70, 112, 'var(--muted)');
    enz(210, 30); sub(210, 116, 0, RED); svg.append(svt(210, 104, '\u26a1 bond stressed', {fill: RED, 'font-size': 11, 'font-weight': 700}));
    enz(350, 40); sub(350, 62, 36); arr(svg, 336, 108, 326, 88, 'var(--muted)'); arr(svg, 364, 108, 374, 88, 'var(--muted)');
    [[70, '1  Substrate binds\nthe active site'], [210, '2  Enzyme changes shape,\nthe bond breaks'], [350, '3  Products leave,\nenzyme is reused']].forEach(([x, t]) => t.split('\n').forEach((ln, i) => svg.append(svt(x, 212 + i * 14, ln, {'font-size': 11, 'font-weight': 600}))));
    return wrapD(svg);
  },
  activation: () => {
    const svg = dia(420, 250, 'Energy graph: an enzyme lowers the activation energy'), X0 = 46, Y0 = 20;
    svg.append(sv('line', {x1: X0, y1: Y0, x2: X0, y2: 200, stroke: 'var(--muted)', 'stroke-width': 2})); svg.append(sv('line', {x1: X0, y1: 200, x2: 405, y2: 200, stroke: 'var(--muted)', 'stroke-width': 2}));
    svg.append(svt(14, 110, 'Energy', {fill: 'var(--muted)', transform: 'rotate(-90 14 110)', 'font-weight': 600})); svg.append(svt(226, 222, 'Progress of the reaction', {fill: 'var(--muted)', 'font-weight': 600}));
    svg.append(sv('line', {x1: X0, y1: 150, x2: 405, y2: 150, stroke: 'var(--line)', 'stroke-dasharray': '4 4'}));
    svg.append(sv('path', {d: 'M50 150 C 100 150, 120 45, 185 45 S 270 178, 340 178', fill: 'none', stroke: RED, 'stroke-width': 3}));
    svg.append(sv('path', {d: 'M50 150 C 100 150, 120 100, 185 100 S 270 178, 340 178', fill: 'none', stroke: GREEN, 'stroke-width': 3, 'stroke-dasharray': '7 5'}));
    svg.append(svt(52, 166, 'reactants', {fill: 'var(--ink)', 'font-size': 11, 'text-anchor': 'start'})); svg.append(svt(342, 192, 'products', {fill: 'var(--ink)', 'font-size': 11, 'text-anchor': 'start'}));
    svg.append(sv('line', {x1: 185, y1: 45, x2: 392, y2: 45, stroke: 'var(--line)', 'stroke-dasharray': '4 4'})); svg.append(sv('line', {x1: 185, y1: 100, x2: 345, y2: 100, stroke: 'var(--line)', 'stroke-dasharray': '4 4'}));
    arr(svg, 392, 150, 392, 47, RED); arr(svg, 345, 150, 345, 102, GREEN);
    svg.append(sv('line', {x1: 232, y1: 20, x2: 262, y2: 20, stroke: RED, 'stroke-width': 3})); svg.append(svt(268, 24, 'without enzyme', {fill: RED, 'font-weight': 700, 'font-size': 11, 'text-anchor': 'start'}));
    svg.append(sv('line', {x1: 232, y1: 36, x2: 262, y2: 36, stroke: GREEN, 'stroke-width': 3, 'stroke-dasharray': '7 5'})); svg.append(svt(268, 40, 'with enzyme', {fill: GREEN, 'font-weight': 700, 'font-size': 11, 'text-anchor': 'start'}));
    svg.append(svt(226, 242, 'Activation energy = the climb from reactants to the top of the hump', {fill: 'var(--ink)', 'font-size': 11}));
    return wrapD(svg);
  },
  cofactor: () => {
    const svg = dia(420, 240, 'A cofactor activating an enzyme'), GOLD2 = '#e0a526';
    const enz = (cx, notch, fill) => { svg.append(sv('ellipse', {cx, cy: 140, rx: 52, ry: 30, fill, stroke: BLUE, 'stroke-width': 2})); svg.append(sv('rect', {x: cx - notch / 2, y: 108, width: notch, height: 20, rx: 4, fill: 'var(--surface)'})); };
    const sub = (cx, y) => { svg.append(sv('rect', {x: cx - 13, y, width: 13, height: 18, rx: 3, fill: GOLD2})); svg.append(sv('rect', {x: cx, y, width: 13, height: 18, rx: 3, fill: GOLD2})); };
    const co = (cx, y) => svg.append(sv('circle', {cx, cy: y, r: 9, fill: GREEN}));
    enz(70, 14, '#7fb3c8'); sub(70, 70); svg.append(svt(70, 62, '\u2717 does not fit', {fill: RED, 'font-weight': 700, 'font-size': 11}));
    enz(210, 14, '#7fb3c8'); co(210, 70); arr(svg, 210, 82, 210, 104, GREEN); svg.append(svt(210, 56, 'cofactor arrives', {fill: GREEN, 'font-weight': 700, 'font-size': 11}));
    enz(350, 36, BLUE); co(350, 138); sub(350, 106);
    [[70, 'Enzyme alone:\ncannot bind substrate'], [210, 'Cofactor or coenzyme\n(for example a vitamin)'], [350, 'Enzyme + cofactor:\nbinds substrate']].forEach(([x, t]) => t.split('\n').forEach((ln, i) => svg.append(svt(x, 196 + i * 14, ln, {'font-size': 11, 'font-weight': 600}))));
    return wrapD(svg);
  },
  eflow5: () => flowDia(['1  The sun supplies light energy', '2  Photosynthetic organisms convert it\ninto energy-rich food molecules', '3  Energy is captured and passed\nthrough living organisms', '4  Energy flows back into the\nenvironment as heat'], 'Energy flow from the sun to heat'),
  photo2: () => flowDia(['1  \u201cPhoto\u201d step\nLight energy is captured; water is split;\noxygen is released as a by-product', '2  \u201cSynthesis\u201d step\nThe captured energy builds glucose\nfrom carbon dioxide'], 'The two steps of photosynthesis'),
  lightpath: () => flowDia(['1  Red and blue light hit chlorophyll', '2  Electrons in chlorophyll become excited', '3  ATP forms and NADPH captures the electrons\n(water is split to replace lost electrons)', '4  ATP and NADPH power the synthesis reactions,\nwhich fix CO2 into glucose'], 'From light energy to sugar'),
  photosyn: () => {
    const svg = dia(420, 210, 'Inputs and outputs of photosynthesis');
    bx(svg, 8, 12, 112, 44, 'Sunlight', {fill: '#fff4cf'}); bx(svg, 8, 82, 112, 44, 'Carbon dioxide\n(CO2)', {fill: 'var(--tag)'}); bx(svg, 8, 152, 112, 44, 'Water\n(H2O)', {fill: '#e3edf4'});
    bx(svg, 160, 56, 100, 96, 'Chloroplast\nPhotosynthesis', {fill: '#d6efdf', stroke: GREEN});
    arr(svg, 120, 34, 158, 82); arr(svg, 120, 104, 158, 104); arr(svg, 120, 174, 158, 126);
    bx(svg, 300, 44, 112, 48, 'Glucose\n(sugar)', {fill: '#fff4cf'}); bx(svg, 300, 118, 112, 48, 'Oxygen\n(O2)', {fill: '#e3edf4'});
    arr(svg, 260, 90, 298, 68); arr(svg, 260, 118, 298, 142);
    svg.append(svt(64, 8, 'Inputs', {fill: BLUE, 'font-weight': 700, 'font-size': 12})); svg.append(svt(356, 36, 'Outputs', {fill: GREEN, 'font-weight': 700, 'font-size': 12}));
    return wrapD(svg);
  },
  atp6: () => flowDia(['Food energy\n(like a gold bar)', 'Converted into ATP\n(like bills and coins)', 'ATP is spent on cell work:\nmuscle contraction, active transport, nerve signals'], 'Food energy is converted to ATP'),
  resp3: () => flowDia(['1  Glycolysis  (cytoplasm)\nGlucose splits into 2 pyruvate; a small amount of ATP', '2  Citric acid cycle  (mitochondria)\nElectrons are stripped; CO2 is released', '3  Electron transport  (mitochondria)\nOxygen accepts the electrons and forms water;\nthe bulk of the ATP is made'], 'The three stages of aerobic respiration'),
  spend6: () => {
    const svg = dia(420, 150, 'How the body spends energy'), W = 360, X0 = 30, parts = [['Basal metabolism', 60, BLUE], ['Digestion', 10, '#e0a526'], ['Physical activity', 30, GREEN]]; let x = X0;
    parts.forEach(([n, pct, c]) => { const w = W * pct / 100; svg.append(sv('rect', {x, y: 46, width: w, height: 40, fill: c})); svg.append(svt(x + w / 2, 71, pct + '%', {fill: '#fff', 'font-weight': 700, 'font-size': 15})); x += w; });
    svg.append(svt(X0 + 108, 36, 'Basal metabolism', {fill: BLUE, 'font-weight': 700})); svg.append(svt(X0 + 234, 36, 'Digestion', {fill: '#a87400', 'font-weight': 700, 'font-size': 11})); svg.append(svt(X0 + 306, 36, 'Activity', {fill: GREEN, 'font-weight': 700}));
    svg.append(svt(210, 112, 'Deliberate exercise is a small part of the activity share', {fill: 'var(--muted)'})); svg.append(svt(210, 132, 'Share of daily energy expenditure', {fill: 'var(--muted)', 'font-size': 11}));
    return wrapD(svg);
  },
  ferm6: () => {
    const svg = dia(420, 220, 'Aerobic respiration or fermentation after glycolysis');
    bx(svg, 10, 82, 100, 56, 'Glycolysis\n(cytoplasm)', {fill: '#d6efdf', stroke: GREEN});
    bx(svg, 170, 14, 240, 78, 'Oxygen present\nCitric acid cycle + electron transport\n(mitochondria): about 30 to 32 ATP', {fill: '#e3edf4'});
    bx(svg, 170, 128, 240, 78, 'No oxygen\nFermentation (cytoplasm):\nlactic acid or alcohol, no extra ATP', {fill: '#fbe9e7'});
    arr(svg, 110, 98, 168, 58); arr(svg, 110, 124, 168, 164);
    return wrapD(svg);
  },
  cycle6: () => {
    const svg = dia(420, 210, 'Photosynthesis and respiration form a cycle');
    bx(svg, 10, 70, 140, 70, 'Photosynthesis\nplants, algae,\nsome bacteria', {fill: '#d6efdf', stroke: GREEN}); bx(svg, 270, 70, 140, 70, 'Aerobic\nrespiration\nnearly all eukaryotes', {fill: '#e3edf4'});
    arr(svg, 152, 92, 268, 92, GREEN); svg.append(svt(210, 76, 'glucose + O2', {fill: GREEN, 'font-weight': 700, 'font-size': 12}));
    arr(svg, 268, 124, 152, 124, BLUE); svg.append(svt(210, 146, 'CO2 + H2O', {fill: BLUE, 'font-weight': 700, 'font-size': 12}));
    svg.append(svt(80, 28, 'Light energy', {fill: '#a87400', 'font-weight': 700})); arr(svg, 80, 34, 80, 66, '#e0a526'); svg.append(svt(340, 28, 'ATP for cell work', {fill: BLUE, 'font-weight': 700})); arr(svg, 340, 66, 340, 34, BLUE);
    svg.append(svt(210, 190, 'The outputs of each process are the inputs of the other', {fill: 'var(--ink)'}));
    return wrapD(svg);
  },
  penicillin: () => flowDia(['1  The antibiotic interferes with cell wall\nsynthesis, weakening the wall', '2  In a hypotonic solution, water flows into\nthe cell and presses on the wall', '3  The weakened wall cannot resist the\ninternal pressure of the water', '4  The cell ruptures'], 'How penicillin bursts a bacterium'),
  transport: () => {
    const svg = dia(420, 250, 'Three ways across the membrane'), panels = [['Simple diffusion', 'no protein, no energy', 'down'], ['Facilitated diffusion', 'protein, no energy', 'down'], ['Active transport', 'protein + energy', 'up']];
    const spots = [[-40, 0], [-10, 14], [30, -4], [-28, 24], [20, 26], [44, 12]];
    panels.forEach(([n, sub, dir], i) => {
      const cx = 70 + i * 140, topN = dir === 'down' ? 6 : 2, botN = dir === 'down' ? 2 : 6;
      svg.append(svt(cx, 14, n, {'font-weight': 700, 'font-size': 12})); svg.append(sv('rect', {x: cx - 60, y: 108, width: 120, height: 26, fill: '#f6dc82', stroke: '#b08d1b', 'stroke-width': 1.5}));
      if (i > 0) svg.append(sv('rect', {x: cx - 14, y: 102, width: 28, height: 38, rx: 6, fill: '#e4f4ec', stroke: GREEN, 'stroke-width': 2}));
      spots.slice(0, topN).forEach(([dx, dy]) => svg.append(sv('circle', {cx: cx + dx, cy: 52 + dy, r: 5, fill: BLUE})));
      spots.slice(0, botN).forEach(([dx, dy]) => svg.append(sv('circle', {cx: cx + dx, cy: 170 + dy, r: 5, fill: BLUE})));
      svg.append(svt(cx, 34, dir === 'down' ? 'higher concentration' : 'lower concentration', {'font-size': 10, fill: 'var(--muted)'})); svg.append(svt(cx, 218, dir === 'down' ? 'lower concentration' : 'higher concentration', {'font-size': 10, fill: 'var(--muted)'}));
      if (dir === 'down') arr(svg, cx, 82, cx, 102, BLUE); else arr(svg, cx, 158, cx, 140, RED);
      svg.append(svt(cx, 238, sub, {'font-size': 11, 'font-weight': 600, fill: dir === 'up' ? RED : GREEN}));
    });
    return wrapD(svg);
  },
  proteinpath: () => flowDia(['Nucleus: provides the instructions', 'Rough ER: proteins are made and packaged into vesicles', 'Vesicles carry the proteins to the Golgi apparatus', 'Golgi: final changes, then packaged into vesicles', 'Vesicles ship the proteins to where they work'], 'A protein\u2019s journey through the cell'),
};
window.practiceFor = l => go('quiz', {ch: l.ch, auto: true});
window.learnExtras = () => [h('h2', {}, 'Quick review'), h('button', {class: 'tile wide', onclick: () => go('cards')}, h('b', {}, 'Flashcards'), h('span', {}, `${dueCards().length} cards due`)), h('button', {class: 'tile wide', onclick: () => go('labs')}, h('b', {}, 'Labs'), h('span', {}, 'Osmosis, membrane transport, sorting and more'))];

// ---------- boot ----------
document.querySelectorAll('#tabs button').forEach(b => b.addEventListener('click', () => { lab = null; run = null; cardSess = null; les = null; go(b.dataset.v); }));
function start(d) {
  if (d && d.view) ui.view = d.view;
  const hv = location.hash.slice(1); if (['plan', 'learn', 'quiz', 'labs', 'teach', 'home'].includes(hv)) ui.view = hv;
  render();
}
if (window.claude?.hot?.ready) window.claude.hot.ready(start); else start({});
