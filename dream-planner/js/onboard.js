// First-run experience: the sign-in screen and the welcome setup.
import { $, esc, ymd, addDays, today, uid, clamp, daysBetween } from './util.js';
import { store, CARDS, commit, auth } from './store.js';

let opts = { toast: () => {}, onChoice: () => {} };
export function initOnboard(o) { opts = { ...opts, ...o }; }

const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const name = () => (store.S && store.S.settings.name) || 'Ifru';
const greeting = () => { const h = new Date().getHours(); return h < 5 ? 'Hello' : h < 12 ? 'Good morning' : h < 18 ? 'Good afternoon' : 'Good evening'; };

const HEART = (size, cls = '') => `<svg class="heart ${cls}" width="${size}" height="${size}" viewBox="0 0 48 48" aria-hidden="true">
 <defs><linearGradient id="hg${size}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#ffb3dd"/></linearGradient></defs>
 <path d="M24 42S6 31 6 18a9 9 0 0 1 18-3 9 9 0 0 1 18 3c0 13-18 24-18 24Z" fill="url(#hg${size})"/>
 <path class="ecgline" pathLength="1" d="M9 24h8l3-6 4 12 3-8 2 2h10" fill="none" stroke="#b0186f" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
const ic = (d) => `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
const IC = {
  cal: '<rect x="3" y="5" width="18" height="16" rx="4"/><path d="M3 10h18M8 3v4M16 3v4"/>',
  book: '<path d="M3 6c3-1 6-1 9 1v13c-3-2-6-2-9-1Zm18 0c-3-1-6-1-9 1v13c3-2 6-2 9-1Z"/>',
  heart: '<path d="M12 21c-5-3-8-6-8-11a4 4 0 0 1 8-2 4 4 0 0 1 8 2c0 5-3 8-8 11Z"/>',
  lock: '<rect x="5" y="11" width="14" height="10" rx="3"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
  eye: '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/>',
  eyeOff: '<path d="M3 3l18 18M10.6 5.1A10 10 0 0 1 12 5c6 0 10 7 10 7a17 17 0 0 1-3.2 3.9M6.6 6.6A17 17 0 0 0 2 12s4 7 10 7a10 10 0 0 0 4.4-1"/><path d="M9.9 9.9a3 3 0 0 0 4.2 4.2"/>',
  check: '<path d="M5 12l5 5 9-10"/>',
  steth: '<path d="M6 3v6a4 4 0 0 0 8 0V3"/><path d="M10 13v3a4 4 0 0 0 8 0v-2"/><circle cx="18" cy="12" r="2"/>',
  undo: '<path d="M9 14L4 9l5-5"/><path d="M4 9h11a5 5 0 0 1 0 10h-3"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
};
const BG = '<div class="g-bg" aria-hidden="true"><i></i><i></i><i></i></div>';
const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

/* ================= sign-in screen ================= */
let gateMode = null;
let gateBusy = false;

// Called after every render: shows the splash, the sign-in screen, or nothing.
export function syncGate() {
  const want = !store.booted ? 'splash' : store.available && !store.user ? (store.setup ? 'signup' : 'login') : null;
  const g = $('gate');
  const app = document.querySelector('.app'), tabs = $('tabbar');
  if (want !== gateMode && !gateBusy) {
    const was = gateMode; gateMode = want;
    if (want) {
      g.hidden = false; g.classList.remove('out');
      g.innerHTML = want === 'splash' ? splashHtml() : gateHtml(want);
      if (want !== 'splash') bindGate(want, was === 'splash');
    } else if (!g.hidden) {
      g.classList.add('out');
      setTimeout(() => { if (!gateMode) { g.hidden = true; g.innerHTML = ''; } }, reduced() ? 0 : 450);
    }
  }
  // Hide the planner behind the sign-in screen and the setup. This uses a class, not the inert
  // attribute: Safari can leave text fields unable to take typing after inert is removed.
  const covered = !!gateMode || tourOpen;
  [app, tabs].forEach((el) => { if (el) { el.removeAttribute('inert'); if (covered) el.setAttribute('aria-hidden', 'true'); else el.removeAttribute('aria-hidden'); } });
  document.documentElement.classList.toggle('locked', covered);
  if (!gateMode && store.booted && store.S && !store.S.settings.onboarded && !tourOpen) openTour();
}

const splashHtml = () => `${BG}<div class="splash" role="status">${HEART(84, 'beat')}<span class="vh">Opening your planner</span></div>`;

function gateHtml(mode) {
  const up = mode === 'signup';
  return `${BG}<div class="g-wrap">
  <section class="g-hero">
   <div class="g-mark">${HEART(76, 'beat draw')}</div>
   <p class="g-eyebrow">Year 3 · Medicine</p>
   <h1 class="g-title">${up ? `Welcome, ${esc(name())}.` : `${greeting()}, ${esc(name())}.`}</h1>
   <p class="g-lede">${up ? 'Your placements, study and wellbeing, together in one calm place made just for you.' : 'Good to see you again. Sign in to pick up where you left off.'}</p>
   <ul class="g-points">
    <li>${ic(IC.cal)}<span>Plan your week the way you'd say it</span></li>
    <li>${ic(IC.book)}<span>Questions, topics, cases and skills in one place</span></li>
    <li>${ic(IC.heart)}<span>Sleep, water, mood and weight, gently tracked</span></li>
   </ul>
  </section>
  <section class="g-card" aria-labelledby="gH">
   <h2 id="gH">${up ? 'Create your account' : 'Sign in'}</h2>
   <p class="g-sub">${up ? 'So your planner is kept safe and follows you from phone to laptop.' : 'Your planner is waiting for you.'}</p>
   <form id="gForm" novalidate>
    ${up ? `<div class="fld"><label for="gName">What should we call you?</label><input id="gName" name="name" value="${esc(name())}" autocomplete="given-name" maxlength="40" required></div>` : ''}
    <div class="fld"><label for="gEmail">Email</label><input id="gEmail" name="email" type="email" inputmode="email" autocomplete="${up ? 'email' : 'username'}" autocapitalize="off" spellcheck="false" required aria-describedby="gEmailErr"><p class="f-err" id="gEmailErr"></p></div>
    <div class="fld"><div class="fld-h"><label for="gPw">Password</label>${up ? '' : '<button type="button" class="g-link" id="gForgot" aria-expanded="false" aria-controls="gForgotMsg">Forgot it?</button>'}</div>
     <div class="pw"><input id="gPw" name="password" type="password" autocomplete="${up ? 'new-password' : 'current-password'}" required ${up ? 'minlength="8"' : ''} aria-describedby="${up ? 'gPwHint ' : ''}gCaps gPwErr"><button type="button" class="pwtoggle" id="gEye" aria-label="Show password" aria-pressed="false">${ic(IC.eye)}</button></div>
     ${up ? `<p class="hint" id="gPwHint"><span class="tk">${ic(IC.check)}</span>At least 8 characters</p>` : ''}
     <p class="hint caps" id="gCaps" hidden>Caps Lock is on</p><p class="f-err" id="gPwErr"></p>
     ${up ? '' : '<p class="hint" id="gForgotMsg" hidden>There\'s no reset email. Ask the person who set up your planner, and they can reset your account. Your planner stays safe.</p>'}
    </div>
    <p class="g-err" id="gErr" role="alert"></p>
    <button class="g-btn" id="gBtn" type="submit"><span class="spin" aria-hidden="true"></span><span class="lbl">${up ? 'Create my planner' : 'Sign in'}</span></button>
   </form>
   <p class="g-fine">${ic(IC.lock)}<span>${up ? 'Private to you. Once your account exists, nobody else can sign up.' : 'You\'ll stay signed in on this device for 60 days.'}</span></p>
  </section></div>`;
}

function bindGate(mode, fromSplash) {
  const up = mode === 'signup';
  const f = $('gForm'), pw = $('gPw'), em = $('gEmail');
  if (fromSplash && !reduced()) $('gate').classList.add('enter');
  // Focus the first field on larger screens only, so phones don't pop the keyboard over the welcome.
  if (matchMedia('(min-width: 900px)').matches) (up ? em : em).focus({ preventScroll: true });
  $('gEye').onclick = () => {
    const show = pw.type === 'password'; pw.type = show ? 'text' : 'password';
    $('gEye').setAttribute('aria-pressed', show); $('gEye').setAttribute('aria-label', show ? 'Hide password' : 'Show password');
    $('gEye').innerHTML = ic(show ? IC.eyeOff : IC.eye); pw.focus();
  };
  const caps = (e) => { if (e.getModifierState) $('gCaps').hidden = !e.getModifierState('CapsLock'); };
  pw.addEventListener('keydown', caps); pw.addEventListener('keyup', caps);
  pw.addEventListener('blur', () => { $('gCaps').hidden = true; });
  if (up) pw.addEventListener('input', () => $('gPwHint').classList.toggle('ok', pw.value.length >= 8));
  const clear = (el, msgId) => el.addEventListener('input', () => { el.removeAttribute('aria-invalid'); $(msgId).textContent = ''; $('gErr').textContent = ''; });
  clear(em, 'gEmailErr'); clear(pw, 'gPwErr');
  if (!up) $('gForgot').onclick = () => { const m = $('gForgotMsg'); m.hidden = !m.hidden; $('gForgot').setAttribute('aria-expanded', !m.hidden); };
  f.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (gateBusy) return;
    const email = em.value.trim(), password = pw.value;
    let bad = null;
    if (!EMAIL.test(email)) { em.setAttribute('aria-invalid', 'true'); $('gEmailErr').textContent = email ? 'That email doesn\'t look quite right.' : 'Enter your email.'; bad = bad || em; }
    if (up ? password.length < 8 : !password) { pw.setAttribute('aria-invalid', 'true'); $('gPwErr').textContent = up ? 'Use at least 8 characters.' : 'Enter your password.'; bad = bad || pw; }
    if (bad) { bad.focus(); return; }
    const btn = $('gBtn');
    gateBusy = true; btn.disabled = true; btn.setAttribute('aria-busy', 'true');
    btn.querySelector('.lbl').textContent = up ? 'Creating your planner…' : 'Signing in…';
    const nm = up ? ($('gName').value.trim().slice(0, 40) || 'Ifru') : undefined;
    if (up && store.S) store.S.settings.name = nm;
    const r = await auth(up ? 'signup' : 'login', { email, password, name: nm });
    gateBusy = false;
    if (r.error) {
      btn.disabled = false; btn.removeAttribute('aria-busy');
      btn.querySelector('.lbl').textContent = up ? 'Create my planner' : 'Sign in';
      $('gErr').textContent = r.error;
      if (!up) { pw.select(); pw.focus(); }
      syncGate();
      return;
    }
    syncGate();
    if (r.choice) opts.onChoice();
    else if (!up) opts.toast(`Welcome back, ${name()}`);
  });
}

/* ================= welcome setup ================= */
let tourOpen = false;
let step = 0;
let draft = null;
const EXAMS = ['End of year OSCE', 'Written paper', 'Progress test', 'Mock OSCE'];
const ROTS = ['General medicine', 'General surgery', 'Paediatrics', 'Obstetrics & gynaecology', 'Psychiatry', 'General practice'];
const STEPS = ['welcome', 'you', 'exam', 'placement', 'targets', 'cards', 'tips'];

function mut(fn) { fn(store.S); commit(); }

export function openTour() {
  if (tourOpen || !store.S) return;
  tourOpen = true;
  const st = store.S.settings;
  const rot = store.S.rotations.find((r) => r.start <= today() && r.end >= today());
  const ex = store.S.exams.filter((e) => e.date >= today()).sort((a, b) => a.date.localeCompare(b.date))[0];
  draft = {
    name: st.name || 'Ifru', gradDate: st.gradDate || '',
    examId: ex ? ex.id : null, exam: ex ? ex.name : '', examDate: ex ? ex.date : '',
    rotId: rot ? rot.id : null, rot: rot ? rot.name : '', rotStart: rot ? rot.start : today(), rotEnd: rot ? rot.end : ymd(addDays(new Date(), 41)),
    sleep: st.sleepMin, water: st.waterGoal, q: st.qGoal, study: st.studyGoal,
    cards: Object.fromEntries(st.cards.map((c) => [c.id, c.on])),
  };
  step = 0;
  let el = $('tour');
  if (!el) { el = document.createElement('div'); el.id = 'tour'; document.body.appendChild(el); }
  el.className = 'tour'; el.hidden = false;
  el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true'); el.setAttribute('aria-labelledby', 'tH');
  el.innerHTML = `${BG}<div class="t-panel"><div class="t-top"><div class="t-prog" id="tProg"></div><button type="button" class="g-link" id="tSkip">Skip for now</button></div><form id="tForm" novalidate></form></div>`;
  $('tSkip').onclick = () => finish(true);
  $('tForm').addEventListener('submit', (e) => { e.preventDefault(); next(); });
  $('tForm').addEventListener('input', () => { const e = $('tErr'); if (e) e.textContent = ''; });
  syncGate();
  paint();
}

function paint(dir = 1) {
  const f = $('tForm');
  const n = STEPS.length - 1;
  $('tProg').innerHTML = step ? `<div class="segs" role="progressbar" aria-label="Setup progress" aria-valuemin="1" aria-valuemax="${n}" aria-valuenow="${step}" aria-valuetext="Step ${step} of ${n}">${Array.from({ length: n }, (_, i) => `<i class="${i < step ? 'on' : ''}"></i>`).join('')}</div><span class="t-count">Step ${step} of ${n}</span>` : '';
  $('tSkip').hidden = step === 0;
  f.innerHTML = `<div class="t-step${reduced() ? '' : dir > 0 ? ' in-r' : ' in-l'}">${STEP_HTML[STEPS[step]]()}</div>`;
  const back = step > 0 ? '<button type="button" class="pill t-back" id="tBack">Back</button>' : '<span></span>';
  const label = step === 0 ? 'Let\'s begin' : step === n ? 'Open my planner' : 'Continue';
  f.insertAdjacentHTML('beforeend', `<div class="t-foot${step ? '' : ' solo'}">${step ? back : ''}<button class="g-btn t-next" type="submit"><span class="lbl">${label}</span></button></div>`);
  if ($('tBack')) $('tBack').onclick = () => { step--; paint(-1); };
  (BIND[STEPS[step]] || (() => {}))();
  const h = $('tH'); if (h) h.focus({ preventScroll: true });
}

const chip = (val, cur, attr) => `<button type="button" class="pill small t-chip${val === cur ? ' on' : ''}" data-${attr}="${esc(val)}" aria-pressed="${val === cur}">${esc(val)}</button>`;
const stepper = (k, label, unit, min, max, stp) => `<div class="t-stepper"><span class="t-sl" id="l_${k}">${label}</span>
 <div class="t-sc"><button type="button" class="iconbtn" data-dec="${k}" aria-label="Less ${label.toLowerCase()}">−</button>
 <input type="number" id="s_${k}" value="${draft[k]}" min="${min}" max="${max}" step="${stp}" inputmode="decimal" aria-labelledby="l_${k}" aria-describedby="u_${k}">
 <button type="button" class="iconbtn" data-inc="${k}" aria-label="More ${label.toLowerCase()}">+</button></div><span class="t-unit" id="u_${k}">${unit}</span></div>`;
const gradLine = (d) => { if (!d) return ''; const n = daysBetween(today(), d); return n > 0 ? `That's <b>${n.toLocaleString()}</b> days until Dr ${esc(draft.name)}.` : n === 0 ? `That's today. Congratulations, Dr ${esc(draft.name)}!` : 'That date has passed. Pick the date you graduate.'; };

const STEP_HTML = {
  welcome: () => `<div class="t-hero">${HEART(120, 'beat draw')}</div>
   <h2 id="tH" tabindex="-1" class="t-big">Hi ${esc(draft.name)}, this is yours.</h2>
   <p class="t-lede">Every part of this planner was made for you and your third year: placements, study, sleep and the little things that keep you well.</p>
   <p class="t-lede soft">Let's make it yours. It takes about a minute.</p>`,
  you: () => `<p class="t-kicker">About you</p><h2 id="tH" tabindex="-1">First, the basics</h2>
   <div class="fld"><label for="tName">Your name</label><input id="tName" value="${esc(draft.name)}" maxlength="40" autocomplete="given-name"></div>
   <div class="fld"><label for="tGrad">When do you graduate? <span class="opt">Optional</span></label><input id="tGrad" type="date" value="${esc(draft.gradDate)}"><p class="hint" id="tGradOut" aria-live="polite">${gradLine(draft.gradDate)}</p></div>`,
  exam: () => `<p class="t-kicker">Study</p><h2 id="tH" tabindex="-1">What's your next big exam?</h2><p class="t-sub">You'll see a countdown to it on your Today page.</p>
   <div class="t-chips" role="group" aria-label="Suggestions">${EXAMS.map((x) => chip(x, draft.exam, 'exam')).join('')}</div>
   <div class="t-row"><div class="fld"><label for="tExam">Exam</label><input id="tExam" value="${esc(draft.exam)}" placeholder="e.g. End of year OSCE" maxlength="60"></div>
   <div class="fld"><label for="tExamD">Date</label><input id="tExamD" type="date" value="${esc(draft.examDate)}" min="${today()}"></div></div>
   <p class="f-err" id="tErr" role="alert"></p><p class="hint">Not sure yet? Leave it empty and add it later in Study.</p>`,
  placement: () => `<p class="t-kicker">Placement</p><h2 id="tH" tabindex="-1">Where are you on placement?</h2><p class="t-sub">Your rotation shows on Today, with how far through it you are.</p>
   <div class="t-chips" role="group" aria-label="Specialties">${ROTS.map((x) => chip(x, draft.rot, 'rot')).join('')}</div>
   <div class="fld"><label for="tRot">Specialty</label><input id="tRot" value="${esc(draft.rot)}" placeholder="e.g. Paediatrics" maxlength="60"></div>
   <div class="t-row"><div class="fld"><label for="tRotS">Starts</label><input id="tRotS" type="date" value="${esc(draft.rotStart)}"></div>
   <div class="fld"><label for="tRotE">Ends</label><input id="tRotE" type="date" value="${esc(draft.rotEnd)}"></div></div>
   <p class="f-err" id="tErr" role="alert"></p><p class="hint">Between placements? Leave it empty.</p>`,
  targets: () => `<p class="t-kicker">Daily targets</p><h2 id="tH" tabindex="-1">Set gentle goals</h2><p class="t-sub">Start small. You can change any of these later in Me &amp; settings.</p>
   <div class="t-steppers">${stepper('sleep', 'Sleep', 'hours a night', 5, 10, 0.5)}${stepper('water', 'Water', 'glasses a day', 1, 20, 1)}${stepper('q', 'Questions', 'a day', 0, 300, 5)}${stepper('study', 'Study', 'minutes a day', 0, 600, 15)}</div>`,
  cards: () => `<p class="t-kicker">Your Today page</p><h2 id="tH" tabindex="-1">What would you like to see each day?</h2><p class="t-sub">Tap to turn cards on or off. You can reorder them later.</p>
   <div class="t-cards" role="group" aria-label="Today cards">${CARDS.map(([id, label]) => `<button type="button" class="t-card${draft.cards[id] ? ' on' : ''}" data-card="${id}" aria-pressed="${!!draft.cards[id]}"><span class="tk">${ic(IC.check)}</span>${esc(label)}</button>`).join('')}</div>
   <p class="f-err" id="tErr" role="alert"></p>`,
  tips: () => `<p class="t-kicker">Before you start</p><h2 id="tH" tabindex="-1">A few things worth knowing</h2>
   <ul class="t-tips">
    <li><span class="t-ic">${ic(IC.sun)}</span><div><b>Today is home</b><span>Tap to log water, sleep, questions and habits. Everything saves by itself.</span></div></li>
    <li><span class="t-ic">${ic(IC.cal)}</span><div><b>Type plans like you'd say them</b><span>"ward round tue 8am" or "teaching every thu 2pm" goes straight into your calendar.</span></div></li>
    <li><span class="t-ic">${ic(IC.steth)}</span><div><b>Study and Placement</b><span>Rate topics, log anonymous cases and get your skills signed off.</span></div></li>
    <li><span class="t-ic">${ic(IC.undo)}</span><div><b>Nothing is permanent</b><span>Undo any change, and adjust everything in Me &amp; settings.</span></div></li>
   </ul>`,
};

const BIND = {
  you: () => { const g = $('tGrad'), n = $('tName'); const up = () => { draft.name = n.value.trim() || 'Ifru'; $('tGradOut').innerHTML = gradLine(g.value); }; g.addEventListener('input', up); n.addEventListener('input', up); },
  exam: () => document.querySelectorAll('[data-exam]').forEach((b) => { b.onclick = () => { $('tExam').value = b.dataset.exam; document.querySelectorAll('[data-exam]').forEach((x) => { x.classList.toggle('on', x === b); x.setAttribute('aria-pressed', x === b); }); $('tExamD').focus(); }; }),
  placement: () => document.querySelectorAll('[data-rot]').forEach((b) => { b.onclick = () => { $('tRot').value = b.dataset.rot; document.querySelectorAll('[data-rot]').forEach((x) => { x.classList.toggle('on', x === b); x.setAttribute('aria-pressed', x === b); }); }; }),
  targets: () => {
    const nudge = (k, d) => { const i = $('s_' + k); const v = clamp((parseFloat(i.value) || 0) + d * parseFloat(i.step), +i.min, +i.max); i.value = v; };
    document.querySelectorAll('[data-dec]').forEach((b) => { b.onclick = () => nudge(b.dataset.dec, -1); });
    document.querySelectorAll('[data-inc]').forEach((b) => { b.onclick = () => nudge(b.dataset.inc, 1); });
  },
  cards: () => document.querySelectorAll('[data-card]').forEach((b) => { b.onclick = () => { const on = !draft.cards[b.dataset.card]; draft.cards[b.dataset.card] = on; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); $('tErr').textContent = ''; }; }),
};

// Save the current step. Returns an error message to stop on this step.
const APPLY = {
  you: () => {
    draft.name = $('tName').value.trim().slice(0, 40) || 'Ifru'; draft.gradDate = $('tGrad').value;
    mut((s) => { s.settings.name = draft.name; s.settings.gradDate = draft.gradDate || null; });
  },
  exam: () => {
    const n = $('tExam').value.trim().slice(0, 60), d = $('tExamD').value;
    if (n && !d) return 'Add the date too, or leave both empty.';
    if (!n && d) return 'Add the exam\'s name too.';
    draft.exam = n; draft.examDate = d;
    if (!n) return;
    mut((s) => { const e = draft.examId && s.exams.find((x) => x.id === draft.examId); if (e) Object.assign(e, { name: n, date: d }); else { draft.examId = uid(); s.exams.push({ id: draft.examId, name: n, date: d, notes: '' }); } });
  },
  placement: () => {
    const n = $('tRot').value.trim().slice(0, 60), a = $('tRotS').value, b = $('tRotE').value;
    draft.rot = n; draft.rotStart = a; draft.rotEnd = b;
    if (!n) return;
    if (!a || !b) return 'Add when it starts and ends.';
    if (b < a) return 'The end date is before the start date.';
    mut((s) => { const r = draft.rotId && s.rotations.find((x) => x.id === draft.rotId); if (r) Object.assign(r, { name: n, start: a, end: b }); else { draft.rotId = uid(); s.rotations.push({ id: draft.rotId, name: n, site: '', lead: '', start: a, end: b, notes: '' }); } });
  },
  targets: () => {
    const v = (k) => { const i = $('s_' + k); return clamp(parseFloat(i.value) || +i.min, +i.min, +i.max); };
    draft.sleep = v('sleep'); draft.water = Math.round(v('water')); draft.q = Math.round(v('q')); draft.study = Math.round(v('study'));
    mut((s) => { s.settings.sleepMin = draft.sleep; s.settings.sleepMax = Math.max(s.settings.sleepMax, draft.sleep + 1); s.settings.waterGoal = draft.water; s.settings.qGoal = draft.q; s.settings.studyGoal = draft.study; });
  },
  cards: () => {
    if (!Object.values(draft.cards).some(Boolean)) return 'Choose at least one card.';
    mut((s) => { s.settings.cards.forEach((c) => { c.on = !!draft.cards[c.id]; }); });
  },
};

function next() {
  const fn = APPLY[STEPS[step]];
  const err = fn && fn();
  if (err) { const e = $('tErr'); if (e) e.textContent = err; return; }
  if (step === STEPS.length - 1) { finish(false); return; }
  step++; paint(1);
}

function finish(skipped) {
  mut((s) => { s.settings.onboarded = true; });
  const el = $('tour');
  const close = () => {
    el.classList.add('out');
    tourOpen = false; store.onChange(); // reveal the planner while the setup fades out
    setTimeout(() => { if (!tourOpen) { el.hidden = true; el.innerHTML = ''; el.className = ''; } }, reduced() ? 0 : 450);
    if (location.hash !== '#today') location.hash = '#today';
  };
  if (skipped) { close(); opts.toast('You can run setup again from Me & settings.'); return; }
  // A short celebration, then into the planner.
  el.querySelector('.t-panel').innerHTML = `<div class="t-done" role="status">${HEART(132, 'beat')}<h2 tabindex="-1" id="tH">You're all set, ${esc(draft.name)}.</h2><p class="t-lede">Your planner is ready. Have a lovely ${new Date().getHours() < 17 ? 'day' : 'evening'}.</p></div>`;
  if (!reduced()) burst(el);
  $('tH').focus({ preventScroll: true });
  setTimeout(close, reduced() ? 1200 : 2100);
}

function burst(el) {
  const wrap = document.createElement('div'); wrap.className = 'burst'; wrap.setAttribute('aria-hidden', 'true');
  for (let i = 0; i < 26; i++) {
    const h = document.createElement('i');
    const a = (Math.PI * 2 * i) / 26 + Math.random() * 0.4, d = 120 + Math.random() * 180;
    h.style.setProperty('--x', `${Math.cos(a) * d}px`); h.style.setProperty('--y', `${Math.sin(a) * d - 60}px`);
    h.style.setProperty('--s', (0.5 + Math.random() * 0.8).toFixed(2)); h.style.animationDelay = `${Math.random() * 0.15}s`;
    wrap.appendChild(h);
  }
  el.appendChild(wrap);
}
