import {
  $, esc, pad, ymd, parseYmd, addDays, monday, today, uid, clamp, daysBetween, clone, MON, DAYS, LONGDAYS,
  fmtDate, fmtDay, relDay, plural, num, dotText, dotSvg, parseWhen,
} from './util.js';
import {
  store, CARDS, AREAS, EVENT_KINDS, blankDay, dayOf, mutDay, commit, boot, auth, resolveLogin, replaceAll,
  startSyncLoop, loadLocal, normalize,
} from './store.js';
import { initOnboard, syncGate, openTour } from './onboard.js';

const S = () => store.S;
const ST = () => store.S.settings;

/* ================= icons and navigation ================= */
const I = {
  today: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
  week: '<rect x="3" y="5" width="18" height="16" rx="4"/><path d="M3 10h18M8 3v4M16 3v4"/>',
  study: '<path d="M3 6c3-1 6-1 9 1v13c-3-2-6-2-9-1Zm18 0c-3-1-6-1-9 1v13c3-2 6-2 9-1Z"/>',
  placement: '<path d="M6 3v6a4 4 0 0 0 8 0V3"/><path d="M10 13v3a4 4 0 0 0 8 0v-2"/><circle cx="18" cy="12" r="2"/>',
  tasks: '<rect x="4" y="4" width="16" height="16" rx="4"/><path d="M8 12l3 3 5-6"/>',
  habits: '<path d="M12 21c-5-3-8-6-8-11a4 4 0 0 1 8-2 4 4 0 0 1 8 2c0 5-3 8-8 11Z"/>',
  body: '<path d="M4 20h16M7 20V10m5 10V6m5 14v-7"/>',
  money: '<rect x="3" y="6" width="18" height="13" rx="3"/><path d="M3 10h18M16 15h2"/>',
  goals: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5" fill="currentColor"/>',
  journal: '<path d="M5 4h10l4 4v12H5z"/><path d="M9 12h6M9 16h4"/>',
  insights: '<path d="M4 19l5-6 4 3 7-9"/><circle cx="20" cy="7" r="1.5"/>',
  me: '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4 4-6 8-6s7 2 8 6"/>',
  more: '<circle cx="5" cy="12" r="1.6" fill="currentColor"/><circle cx="12" cy="12" r="1.6" fill="currentColor"/><circle cx="19" cy="12" r="1.6" fill="currentColor"/>',
};
const icon = (k, s = 22) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${I[k]}</svg>`;
const VIEWS = [
  ['today', 'Today', 'Today'], ['week', 'Calendar', 'My week'], ['study', 'Study', 'Study'], ['placement', 'Placement', 'Placement'],
  ['tasks', 'To do', 'To do'], ['habits', 'Habits', 'Habits'], ['body', 'Body & weight', 'Body & weight'], ['money', 'Money', 'Money'],
  ['goals', 'Goals', 'Goals for the year'], ['journal', 'Journal', 'Journal'], ['insights', 'Insights', 'Insights'], ['me', 'Me & settings', 'Me & settings'],
];
const TABS = ['today', 'week', 'study', 'placement'];
let view = 'today';

/* ================= shared helpers ================= */
const TICK = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#8a0e5a" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12l5 5 9-10"/></svg>';
const PEN = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 20h4L19 9l-4-4L4 16z"/></svg>';
const LB = 0.45359237;
const cardOn = (id) => (ST().cards.find((c) => c.id === id) || {}).on;
const wDisp = (kg) => (ST().units === 'lb' ? kg / LB : kg);
const wStore = (v) => (ST().units === 'lb' ? v * LB : v);
const fmtW = (kg, unit = true) => (kg == null ? '–' : wDisp(kg).toFixed(1) + (unit ? ' ' + ST().units : ''));
const money = (n) => { const v = Math.round((n || 0) * 100) / 100; return esc(ST().currency) + v.toLocaleString('en', { minimumFractionDigits: v % 1 ? 2 : 0, maximumFractionDigits: 2 }); };
const fmtH = (v) => { const h = Math.floor(v), m = Math.round((v - h) * 60); return `${h}:${pad(m)}`; };
const kindOf = (k) => EVENT_KINDS.find((x) => x[0] === k) || EVENT_KINDS[5];
const wd = (date) => (parseYmd(date).getDay() + 6) % 7;
const activeHabits = (date) => S().habits.filter((h) => !h.archived && (h.days || []).includes(wd(date)));
const btnCheck = (a, id, on, label, sub = '') => `<button class="check" data-a="${a}" data-id="${esc(id)}" aria-pressed="${!!on}"><i>${TICK}</i><span class="lbl">${esc(label)}${sub ? `<small>${sub}</small>` : ''}</span></button>`;
const editBtn = (a, id, label) => `<button class="iconbtn" data-a="${a}" data-id="${esc(id)}" aria-label="Edit ${esc(label)}">${PEN}</button>`;
const ringSvg = (frac, big, small, id = '') => `<svg class="ring" viewBox="0 0 140 140" aria-hidden="true"><circle cx="70" cy="70" r="56" stroke="rgba(255,255,255,.16)"/><circle class="fg"${id ? ` id="${id}"` : ''} cx="70" cy="70" r="56" stroke-dasharray="351.9" stroke-dashoffset="${(351.9 * (1 - clamp(frac, 0, 1))).toFixed(1)}"/><text x="70" y="74"${id ? ` id="${id}T"` : ''}>${esc(big)}</text><text x="70" y="94" class="s">${esc(small)}</text></svg>`;

// One part per Today card that is switched on and has something to measure.
// Each part: { id, label, v (0..1), next (what would raise it, or '') }.
function scoreParts(date = today()) {
  const s = S(), st = s.settings, d = dayOf(s, date), P = [];
  const add = (id, label, v, next) => P.push({ id, label, v: clamp(v, 0, 1), next: v >= 1 ? '' : next });
  const left = (n, one, many) => `${n.toLocaleString('en')} more ${n === 1 ? one : many}`;
  if (cardOn('sleep')) {
    const v = d.sleep == null ? 0 : d.sleep >= st.sleepMin && d.sleep <= st.sleepMax ? 1 : d.sleep >= st.sleepMin - 1 && d.sleep <= st.sleepMax + 1 ? 0.6 : 0.3;
    add('sleep', 'Sleep', v, d.sleep == null ? 'Log last night\'s sleep' : 'Aim for ' + st.sleepMin + '–' + st.sleepMax + ' h tonight');
  }
  if (cardOn('water')) { const g = st.waterGoal || 8; add('water', 'Water', d.water / g, 'Drink ' + left(Math.max(1, g - d.water), 'glass', 'glasses')); }
  if (cardOn('study') || cardOn('focus')) {
    const qs = st.qGoal ? Math.min(d.q / st.qGoal, 1) : null, an = st.ankiGoal ? Math.min((d.anki || 0) / st.ankiGoal, 1) : null, mn = st.studyGoal ? Math.min(d.focus / st.studyGoal, 1) : null;
    const xs = (cardOn('study') ? [qs, an, mn] : [mn]).filter((x) => x != null);
    if (xs.length) {
      const v = xs.reduce((x, y) => x + y, 0) / xs.length;
      const opts = [[qs, () => left(Math.max(1, st.qGoal - d.q), 'question', 'questions')], [an, () => left(Math.max(1, st.ankiGoal - (d.anki || 0)), 'Anki review', 'Anki reviews')], [mn, () => left(Math.max(1, st.studyGoal - d.focus), 'study minute', 'study minutes')]]
        .filter(([x], i) => x != null && x < 1 && (cardOn('study') || i === 2)).sort((x, y) => x[0] - y[0]);
      add('study', 'Study', v, opts.length ? opts[0][1]() : '');
    }
  }
  const hs = activeHabits(date);
  if (cardOn('habits') && hs.length) { const n = hs.filter((h) => d.habits[h.id]).length; add('habits', 'Habits', n / hs.length, left(hs.length - n, 'habit', 'habits') + ' to tick off'); }
  if (cardOn('tasks')) {
    const rel = s.tasks.filter((x) => x.due && x.due <= date && (!x.done || x.done === date));
    if (rel.length) { const n = rel.filter((x) => x.done === date).length; add('tasks', 'To do', n / rel.length, left(rel.length - n, 'task', 'tasks') + ' due'); }
  }
  if (cardOn('weight')) add('weight', 'Weigh-in', s.weights.some((w) => w.date === date) ? 1 : 0, 'Log today\'s weight');
  if (cardOn('mood')) add('mood', 'Mood', (d.mood ? 0.6 : 0) + (String(d.journal || '').trim() ? 0.4 : 0), d.mood ? 'Write one line about today' : 'Pick how you feel today');
  if (cardOn('supps') && s.supps.length) { const miss = s.supps.filter((x) => !d.taken[x.id]); add('supps', 'Supplements', 1 - miss.length / s.supps.length, miss.length ? 'Take ' + miss[0].name + (miss.length > 1 ? ` and ${miss.length - 1} more` : '') : ''); }
  if (cardOn('steps') && st.stepGoal) add('steps', 'Steps', d.steps / st.stepGoal, left(Math.max(1, st.stepGoal - d.steps), 'step', 'steps'));
  if (cardOn('reading') && st.readGoal) add('reading', 'Reading', d.reading / st.readGoal, left(Math.max(1, st.readGoal - d.reading), 'page', 'pages'));
  if (cardOn('spend') && st.budget > 0) {
    const dt = parseYmd(date), allow = st.budget / new Date(dt.getFullYear(), dt.getMonth() + 1, 0).getDate();
    const spent = s.spend.filter((x) => x.date === date).reduce((a, x) => a + x.amt, 0);
    add('spend', 'Budget', spent <= allow ? 1 : 1 - (spent - allow) / allow, 'Over today\'s budget by ' + money(spent - allow));
  }
  return P;
}
function score(date) {
  const P = scoreParts(date);
  return P.length ? Math.round(P.reduce((a, p) => a + p.v, 0) / P.length * 100) : 0;
}

/* ================= changes, undo, toast ================= */
const undoStack = [];
function act(fn, dates = [today()]) {
  undoStack.push(JSON.stringify(S()));
  if (undoStack.length > 40) undoStack.shift();
  fn(S());
  for (const d of dates) if (S().days[d]) S().scores[d] = score(d);
  commit(); render();
}
$('undo').onclick = () => { const s = undoStack.pop(); if (!s) return; store.S = normalize(JSON.parse(s)); commit(); render(); toast('Undone'); };
let toastT = 0;
function toast(msg) { const t = $('toast'); t.textContent = msg; t.classList.add('show'); clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove('show'), 2600); }

/* ================= edit dialog ================= */
function fieldHtml(f) {
  const id = 'f_' + f.k, v = f.value ?? '';
  const lab = (inner) => `<label class="fld" for="${id}">${esc(f.label)}${inner}</label>`;
  if (f.type === 'note') return `<p class="sub">${esc(f.text)}</p>`;
  if (f.type === 'textarea') return lab(`<textarea id="${id}" rows="${f.rows || 4}" placeholder="${esc(f.ph || '')}">${esc(v)}</textarea>`);
  if (f.type === 'select') return lab(`<select id="${id}">${f.options.map((o) => { const [ov, ol] = Array.isArray(o) ? o : [o, o]; return `<option value="${esc(ov)}"${String(ov) === String(v) ? ' selected' : ''}>${esc(ol)}</option>`; }).join('')}</select>`);
  if (f.type === 'days') return `<fieldset class="fld" style="border:0;padding:0;margin:0"><legend style="padding:0 0 6px">${esc(f.label)}</legend><div class="daypick">${DAYS.map((d, i) => `<label><input type="checkbox" name="${id}" value="${i}"${(v || []).includes(i) ? ' checked' : ''}>${d}</label>`).join('')}</div></fieldset>`;
  if (f.type === 'kind') return `<fieldset class="fld" style="border:0;padding:0;margin:0"><legend style="padding:0 0 6px">${esc(f.label)}</legend><div class="swatches">${EVENT_KINDS.map(([k, l, c]) => `<label><input type="radio" name="${id}" value="${k}"${k === v ? ' checked' : ''}><i style="background:${c}"></i>${l}</label>`).join('')}</div></fieldset>`;
  if (f.type === 'check') return `<label class="fld" style="display:flex;align-items:center;gap:10px;color:#fff"><input type="checkbox" id="${id}"${v ? ' checked' : ''}>${esc(f.label)}</label>`;
  return lab(`<input id="${id}" type="${f.type || 'text'}" value="${esc(v)}"${f.step ? ` step="${f.step}"` : ''}${f.min != null ? ` min="${f.min}"` : ''}${f.max != null ? ` max="${f.max}"` : ''}${f.req ? ' required' : ''} placeholder="${esc(f.ph || '')}" autocomplete="${f.ac || 'off'}"${f.type === 'number' ? ' inputmode="decimal"' : ''}>`);
}
function collect(fields) {
  const out = {};
  for (const f of fields) {
    const id = 'f_' + f.k;
    if (f.type === 'note') continue;
    if (f.type === 'days') out[f.k] = [...document.querySelectorAll(`input[name="${id}"]:checked`)].map((x) => +x.value);
    else if (f.type === 'kind') out[f.k] = (document.querySelector(`input[name="${id}"]:checked`) || {}).value || 'personal';
    else if (f.type === 'check') out[f.k] = $(id).checked;
    else if (f.type === 'number') out[f.k] = num($(id).value);
    else out[f.k] = $(id).value.trim();
  }
  return out;
}
function openEditor({ title, intro, fields = [], save, del, saveLabel = 'Save', delLabel = 'Delete', extra = '' }) {
  const dlg = $('dlg');
  dlg.innerHTML = `<form id="edForm" novalidate><h2>${esc(title)}</h2>${intro ? `<p class="sub">${esc(intro)}</p>` : ''}${fields.map(fieldHtml).join('')}${extra}
   <p class="sub warn" id="edErr" aria-live="polite"></p>
   <div class="actions">${del ? `<button type="button" class="pill danger left" id="edDel">${esc(delLabel)}</button>` : ''}<button type="button" class="pill" id="edCancel">Cancel</button>${save ? `<button class="pill solid" type="submit">${esc(saveLabel)}</button>` : ''}</div></form>`;
  if (!dlg.open) dlg.showModal();
  const first = dlg.querySelector('input:not([type=checkbox]):not([type=radio]),textarea,select');
  if (first && matchMedia('(pointer:fine)').matches) first.focus();
  $('edCancel').onclick = () => dlg.close();
  if (del) {
    let armed = false;
    $('edDel').onclick = async () => {
      if (!armed) { armed = true; $('edDel').textContent = 'Tap again to confirm'; return; }
      const r = await del(); if (r && r.error) { $('edErr').textContent = r.error; return; }
      dlg.close();
    };
  }
  $('edForm').onsubmit = async (e) => {
    e.preventDefault();
    if (!save) return;
    const v = collect(fields);
    for (const f of fields) if (f.req && (v[f.k] == null || v[f.k] === '')) { $('edErr').textContent = `Add ${f.label.toLowerCase()}.`; return; }
    const btn = e.submitter; if (btn) btn.disabled = true;
    const r = await save(v);
    if (btn) btn.disabled = false;
    if (r && r.error) { $('edErr').textContent = r.error; return; }
    if (!(r && r.keepOpen)) dlg.close();
  };
}
const confirmBox = (title, intro, label, fn) => openEditor({ title, intro, saveLabel: label, save: () => { fn(); } });

/* ================= header ================= */
function renderChrome() {
  const st = ST(), h = new Date().getHours(), now = new Date();
  $('hello').textContent = `${h < 12 ? 'Good morning' : h < 18 ? 'Good afternoon' : 'Good evening'}, ${st.name || 'Ifru'} · ${LONGDAYS[now.getDay()]} ${now.getDate()} ${MON[now.getMonth()]}`;
  const v = VIEWS.find((x) => x[0] === view);
  $('vtitle').textContent = view === 'today' ? 'Today' : v[2];
  $('scoreBox').hidden = true; // the score has its own card on Today
  $('score').innerHTML = `${score(today())}<sup>%</sup>`;
  $('undo').disabled = !undoStack.length;
  const a = $('acct');
  a.hidden = !store.available && !store.user;
  a.textContent = store.user ? (store.user.name || 'My account') : (store.setup ? 'Create account' : 'Sign in');
  $('nav').innerHTML = VIEWS.map(([id, label]) => `<a class="navlink" href="#${id}"${id === view ? ' aria-current="page"' : ''}>${icon(id === 'week' ? 'week' : id)}${label}</a>`).join('');
  $('tabbar').innerHTML = TABS.map((id) => `<a href="#${id}"${id === view ? ' aria-current="page"' : ''}>${icon(id)}${VIEWS.find((x) => x[0] === id)[1]}</a>`).join('') +
    `<button data-a="more"${TABS.includes(view) ? '' : ' aria-current="page"'}>${icon('more')}More</button>`;
  $('sync').textContent = store.status;
}
store.onStatus = (t) => { $('sync').textContent = t; };

/* ================= TODAY ================= */
function todayAgenda() {
  const s = S(), t = today();
  const evs = eventsOn(t);
  const rot = currentRotation();
  const ex = s.exams.filter((e) => e.date >= t).sort((a, b) => a.date.localeCompare(b.date))[0];
  const grad = ST().gradDate;
  return `<div class="agenda">
   <div class="card"><div class="ch" style="margin-bottom:4px">${icon('week', 20)} Today's plan<span class="end"><button class="pill small" data-a="newEvent">Add</button></span></div>
    ${evs.length ? `<div class="chipline">${evs.map((e) => `<button class="evchip" data-a="editEvent" data-id="${esc(e.id)}" style="border:0;color:#fff"><i style="background:${kindOf(e.kind)[2]}"></i>${esc(e.time)} ${esc(e.title)}</button>`).join('')}</div>` : '<p class="sub">Nothing booked today.</p>'}</div>
   <div class="card"><div class="ch" style="margin-bottom:4px">${icon('placement', 20)} Placement</div>
    ${rot ? `<p><b>${esc(rot.name)}</b>${rot.site ? ` · ${esc(rot.site)}` : ''}</p><p class="sub">Week ${Math.floor(daysBetween(rot.start, t) / 7) + 1} of ${Math.max(1, Math.ceil((daysBetween(rot.start, rot.end) + 1) / 7))} · ends ${relDay(rot.end)}</p><div class="bar"><i style="width:${clamp(daysBetween(rot.start, t) / Math.max(1, daysBetween(rot.start, rot.end)) * 100, 0, 100)}%"></i></div>`
    : `<p class="sub">No placement today.</p><div class="btns"><a class="pill small" href="#placement">Add your rotations</a></div>`}</div>
   <div class="card"><div class="ch" style="margin-bottom:4px">${icon('study', 20)} Countdown</div>
    ${ex ? `<p class="countdown">${daysBetween(t, ex.date)} <small class="sub">days</small></p><p class="sub">to ${esc(ex.name)} · ${fmtDate(ex.date)}</p>` : '<p class="sub">No exams added yet.</p><div class="btns"><button class="pill small" data-a="newExam">Add an exam</button></div>'}
    ${grad ? `<p class="sub" style="margin-top:8px">Dr ${esc(ST().name || 'Ifru')} in <b style="color:#fff">${Math.max(0, daysBetween(t, grad)).toLocaleString('en')}</b> days</p>` : ''}</div>
  </div>`;
}

const CARD_HTML = {
  sleep() {
    const st = ST(), d = dayOf(S());
    const last7 = [...Array(7)].map((_, i) => dayOf(S(), ymd(addDays(new Date(), -i))).sleep).filter((x) => x != null);
    return `<article class="card wide"><div class="ch"><span class="ic">${moonIc}</span>Sleep<span class="end"><span class="pill small" id="sleepState">Not logged</span><span class="pill small">Goal ${st.sleepMin}–${st.sleepMax} h</span></span></div>
    <div class="sleepbody"><svg id="dial" viewBox="-30 20 360 170" role="slider" tabindex="0" aria-label="Hours slept last night" aria-valuemin="3" aria-valuemax="11"></svg>
     <div><p class="range" id="sleepRange"></p>
      <label class="inline" for="wake">Woke up at <input type="time" id="wake" data-c="wake" value="${esc(st.wake)}"></label>
      <p class="sub">${last7.length ? `Average over ${plural(last7.length, 'night')}: <b style="color:#fff">${fmtH(last7.reduce((a, b) => a + b, 0) / last7.length)} h</b>` : 'Drag the dial to log last night.'}</p>
      ${d.sleep != null ? '<div class="btns"><button class="pill small" data-a="clearSleep">Clear</button></div>' : ''}</div></div></article>`;
  },
  water() {
    const st = ST(), d = dayOf(S()), lv = Math.min(d.water / (st.waterGoal || 8), 1);
    return `<article class="card"><div class="ch"><span class="ic">${dropIc}</span>Food &amp; water</div>
    <div class="wbody">${glassSvg(lv)}<div><button class="val" data-a="setNum" data-id="water" style="background:none;border:0;padding:0" aria-label="Set glasses">${dotSvg(String(d.water), 54)}</button>
     <p class="sub">of ${st.waterGoal} glasses · ${(d.water * st.glassMl / 1000).toFixed(2).replace(/0$/, '')} L</p>
     <div class="btns"><button class="pill solid" data-a="water" data-id="1">+ glass</button><button class="pill" data-a="water" data-id="-1"${d.water ? '' : ' disabled'}>− glass</button></div></div></div></article>`;
  },
  study() {
    const st = ST(), d = dayOf(S()), pct = d.q ? Math.round(d.qRight / d.q * 100) : null;
    return `<article class="card"><div class="ch"><span class="ic">${icon('study', 20)}</span>Study today<span class="end"><button class="pill small" data-a="logStudy">Log</button></span></div>
    <div class="trio"><div class="kpi"><b>${d.q}</b><span>of ${st.qGoal} questions</span></div><div class="kpi"><b>${pct == null ? '–' : pct + '%'}</b><span>correct</span></div><div class="kpi"><b>${d.anki}</b><span>Anki reviews</span></div></div>
    <div class="bar"><i style="width:${Math.min(d.focus / (st.studyGoal || 1) * 100, 100)}%"></i></div>
    <p class="sub">${d.focus} of ${st.studyGoal} study minutes</p>
    <div class="btns"><button class="pill solid" data-a="qPlus" data-id="10">+10 questions</button><button class="pill" data-a="ankiPlus" data-id="50">+50 Anki</button><button class="pill" data-a="studyPlus" data-id="30">+30 min</button></div></article>`;
  },
  focus() {
    const t = timer;
    return `<article class="card"><div class="ch"><span class="ic">${clockIc}</span>Focus timer</div>
    <div class="timer">${ringSvg(t.left / t.total, fmtClock(t.left), t.mode === 'focus' ? 'focus' : 'break', 'tRing')}
     <div class="btns" style="flex-direction:column;margin:0"><button class="pill solid" data-a="timerGo" id="tGo">${t.running ? 'Pause' : t.left < t.total ? 'Resume' : 'Start'}</button><button class="pill" data-a="timerReset">Reset</button>
     <div class="pills"><button class="pill small${t.mode === 'focus' ? ' on' : ''}" data-a="timerMode" data-id="focus">${ST().focusLen} min</button><button class="pill small${t.mode === 'break' ? ' on' : ''}" data-a="timerMode" data-id="break">5 min break</button></div></div></div>
    <p class="sub" style="margin-top:8px">Finished focus blocks are added to today's study minutes.</p></article>`;
  },
  habits() {
    const t = today(), d = dayOf(S()), hs = activeHabits(t);
    const groups = [...new Set(hs.map((h) => h.group || 'Other'))];
    return `<article class="card"><div class="ch"><span class="ic">${icon('habits', 20)}</span>Habits<span class="end"><a class="pill small" href="#habits">Edit</a></span></div>
    ${hs.length ? groups.map((g) => `<p class="sub" style="margin-top:6px">${esc(g)}</p>` + hs.filter((h) => (h.group || 'Other') === g).map((h) => { const sk = streak(h); return btnCheck('habit', h.id, d.habits[h.id], h.name, sk > 1 ? `${sk} day streak` : ''); }).join('')).join('') : '<p class="empty">No habits for today. Add some on the Habits page.</p>'}</article>`;
  },
  tasks() {
    const t = today(), list = S().tasks.filter((x) => !x.done && x.due && x.due <= t).sort(taskSort);
    const doneToday = S().tasks.filter((x) => x.done === t);
    return `<article class="card"><div class="ch"><span class="ic">${icon('tasks', 20)}</span>To do<span class="end"><a class="pill small" href="#tasks">All</a></span></div>
    <div class="list">${list.map(taskRow).join('')}${doneToday.map(taskRow).join('')}</div>${!list.length && !doneToday.length ? '<p class="empty">Nothing due today.</p>' : ''}
    <form class="add" data-f="quickTask"><input name="t" placeholder="Add a task: e.g. e-portfolio reflection fri" aria-label="New task" autocomplete="off"><button class="pill">Add</button></form></article>`;
  },
  weight() {
    const ws = sortedWeights(), last = ws[ws.length - 1], st = ST();
    const wk = last ? ws.filter((w) => w.date <= ymd(addDays(parseYmd(last.date), -6))).pop() : null;
    const diff = last && wk ? last.kg - wk.kg : null;
    return `<article class="card"><div class="ch"><span class="ic">${scaleIc}</span>Weight<span class="end"><a class="pill small" href="#body">History</a></span></div>
    <p class="big">${last ? fmtW(last.kg, false) : '–'}<small>${st.units}</small></p>
    <p class="sub">${last ? `Logged ${relDay(last.date)}` : 'Not logged yet'}${diff != null ? ` · ${diff > 0 ? '+' : ''}${wDisp(diff).toFixed(1)} ${st.units} in a week` : ''}${last && st.weightGoal ? ` · ${Math.abs(wDisp(last.kg - st.weightGoal)).toFixed(1)} ${st.units} to goal` : ''}</p>
    ${spark(ws.slice(-30).map((w) => w.kg))}
    <form class="add" data-f="quickWeight"><input name="w" type="number" step="0.1" min="20" max="400" inputmode="decimal" placeholder="Today's weight (${st.units})" aria-label="Weight"><button class="pill solid">Log</button></form></article>`;
  },
  mood() {
    const d = dayOf(S());
    return `<article class="card"><div class="ch"><span class="ic">${smileIc}</span>Mood &amp; reflection</div>
    <div class="faces">${[1, 2, 3, 4, 5].map((n) => `<button class="face" data-a="mood" data-id="${n}" aria-pressed="${d.mood === n}" aria-label="${MOODS[n - 1]}">${face(n)}</button>`).join('')}</div>
    <p class="sub" style="text-align:center;margin:4px 0 10px">${d.mood ? MOODS[d.mood - 1] : 'How was today?'}</p>
    <label class="sub" for="journal">One line about today</label>
    <textarea id="journal" rows="3" data-journal="${today()}" placeholder="What did you learn, what went well, what are you grateful for?">${esc(d.journal)}</textarea></article>`;
  },
  supps() {
    const d = dayOf(S()), sp = S().supps.slice().sort((a, b) => a.time.localeCompare(b.time));
    const have = new Set(S().supps.map((x) => x.name.toLowerCase()));
    return `<article class="card"><div class="ch"><span class="ic">${pillIc}</span>Supplements</div>
    <div class="supps">${sp.map((x) => `<div class="supp${d.taken[x.id] ? ' on' : ''}"><button class="sb" data-a="take" data-id="${esc(x.id)}" aria-pressed="${!!d.taken[x.id]}">${capsule(x.c || 0)}<span class="time">${esc(x.time)}</span><b>${esc(x.name)}</b><small>${d.taken[x.id] ? 'Taken' : 'Tap when taken'}</small></button>${editBtn('editSupp', x.id, x.name)}</div>`).join('')}</div>
    ${sp.length ? '' : '<p class="empty">Add what you take, then tap each one when it\'s done.</p>'}
    <form class="add" data-f="addSupp"><input name="n" placeholder="Add a supplement" aria-label="Supplement" autocomplete="off"><input name="t" type="time" value="09:00" aria-label="Time"><button class="pill">Add</button></form>
    <div class="pills" style="margin-top:8px">${SUPP_SUGG.filter(([n]) => !have.has(n.toLowerCase())).map(([n, t]) => `<button class="pill ghost small" data-a="suggSupp" data-id="${esc(n)}|${t}">+ ${esc(n)}</button>`).join('')}</div></article>`;
  },
  steps() {
    const d = dayOf(S()), g = ST().stepGoal;
    return `<article class="card"><div class="ch"><span class="ic">${shoeIc}</span>Steps</div>
    <div class="ringrow"><button data-a="setNum" data-id="steps" style="background:none;border:0;padding:0" aria-label="Set steps">${ringSvg(d.steps / g, d.steps.toLocaleString('en'), 'of ' + g.toLocaleString('en'))}</button>
    <div class="btns" style="flex-direction:column"><button class="pill solid" data-a="steps" data-id="1000">+1,000</button><button class="pill" data-a="steps" data-id="-1000"${d.steps ? '' : ' disabled'}>−1,000</button></div></div></article>`;
  },
  reading() {
    const d = dayOf(S()), g = ST().readGoal;
    return `<article class="card"><div class="ch"><span class="ic">${icon('study', 20)}</span>Reading</div>
    <div class="counter"><button class="round" data-a="read" data-id="-1" aria-label="One page less"${d.reading ? '' : ' disabled'}>−</button><button class="val" data-a="setNum" data-id="reading">${dotSvg(String(d.reading), 54)}<span class="sub">pages today</span></button><button class="round" data-a="read" data-id="1" aria-label="One page more">+</button></div>
    <div class="bar"><i style="width:${Math.min(d.reading / g * 100, 100)}%"></i></div><p class="sub">Goal ${g} pages</p></article>`;
  },
  spend() {
    const t = today(), m = t.slice(0, 7), st = ST();
    const month = S().spend.filter((x) => x.date.startsWith(m)).reduce((a, x) => a + x.amt, 0);
    const day = S().spend.filter((x) => x.date === t).reduce((a, x) => a + x.amt, 0);
    return `<article class="card"><div class="ch"><span class="ic">${icon('money', 20)}</span>Spending<span class="end"><a class="pill small" href="#money">Details</a></span></div>
    <p class="big">${money(day)}<small>today</small></p>
    ${st.budget ? `<div class="bar${month > st.budget ? ' over' : ''}"><i style="width:${Math.min(month / st.budget * 100, 100)}%"></i></div><p class="sub">${money(month)} of ${money(st.budget)} this month</p>` : `<p class="sub">${money(month)} this month</p>`}
    <form class="add" data-f="quickSpend"><input name="a" type="number" step="0.01" min="0" inputmode="decimal" placeholder="Amount" aria-label="Amount"><select name="c" aria-label="Category">${st.cats.map((c) => `<option>${esc(c)}</option>`).join('')}</select><button class="pill">Add</button></form></article>`;
  },
  medals() {
    const m0 = monday(new Date()), t = today(), at = ST().medalAt;
    return `<article class="card"><div class="ch"><span class="ic">${medalIc}</span>Medals this week</div>
    <div class="medals">${DAYS.map((d, i) => { const ds = ymd(addDays(m0, i)), sc = ds === t ? score(t) : S().scores[ds]; return `<div class="medal${sc >= at ? ' won' : ''}${ds === t ? ' today' : ''}"><b>${d.slice(0, 2)}</b><span>${ds > t || sc == null ? '' : sc + '%'}</span></div>`; }).join('')}</div>
    <p class="sub">A medal on every day you finish ${at}% or more.</p></article>`;
  },
  people() {
    const t = today();
    return `<article class="card"><div class="ch"><span class="ic">${icon('habits', 20)}</span>People I love</div>
    <div class="list">${S().people.map((p) => { const due = p.every && (!p.last || daysBetween(p.last, t) >= p.every); return `<div class="row"><span class="avatar">${esc((p.name[0] || '?').toUpperCase())}</span><div class="grow">${esc(p.name)}<small${due ? ' class="warn"' : ''}>${p.last ? 'Last talked ' + relDay(p.last) : 'Not yet'}${due ? ' · time to check in' : ''}</small></div><button class="pill small" data-a="called" data-id="${esc(p.id)}"${p.last === t ? ' disabled' : ''}>${p.last === t ? 'Today' : 'We talked'}</button>${editBtn('editPerson', p.id, p.name)}</div>`; }).join('')}</div>
    ${S().people.length ? '' : '<p class="empty">Add the people you want to stay close to.</p>'}
    <form class="add" data-f="addPerson"><input name="n" placeholder="Add someone" aria-label="Name" autocomplete="off"><button class="pill">Add</button></form></article>`;
  },
};

const GRADES = [[100, 'A perfect day'], [85, 'Outstanding'], [60, 'A great day'], [30, 'Building momentum'], [1, 'Warming up'], [0, 'A fresh start']];
let scoreSeen = false;
function scoreCard() {
  const anim = !scoreSeen; scoreSeen = true;
  const t = today(), st = ST(), P = scoreParts(t), sc = score(t);
  if (!P.length) return `<article class="card scorecard"><div class="sc-text"><p class="sc-k">Today's score</p><h2>No score yet</h2><p class="sub">Turn on some cards in Me &amp; settings, and your score builds as you use them.</p></div></article>`;
  const ago = (n) => S().scores[ymd(addDays(new Date(), -n))];
  const past = [1, 2, 3, 4, 5, 6, 7].map(ago).filter((x) => x != null);
  const avg = past.length ? Math.round(past.reduce((a, b) => a + b, 0) / past.length) : null;
  const y = ago(1);
  const grade = GRADES.find(([min]) => sc >= min)[1];
  const won = sc >= st.medalAt;
  const sub = sc === 0 ? 'Every tap on the cards below adds to it.' : sc === 100 ? 'Everything on your page is done. Rest well.' : won ? 'You\'ve earned today\'s medal. Anything more is a bonus.' : `${st.medalAt - sc}% more for today's medal.`;
  const next = P.filter((p) => p.v < 1 && p.next).sort((a, b) => a.v - b.v).slice(0, 3);
  const R = 62, C = 2 * Math.PI * R;
  return `<article class="card scorecard${won ? ' won' : ''}" aria-labelledby="scH">
   <div class="sc-main">
    <svg class="sc-ring" viewBox="0 0 160 160" role="img" aria-label="Today's score: ${sc} out of 100">
     <defs><linearGradient id="scg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffd0ea"/><stop offset="1" stop-color="#fff"/></linearGradient></defs>
     <circle cx="80" cy="80" r="${R}" class="sc-track"/><circle cx="80" cy="80" r="${R}" class="sc-fg${anim ? ' anim' : ''}" stroke="url(#scg)" stroke-dasharray="${C.toFixed(1)}" stroke-dashoffset="${(C * (1 - sc / 100)).toFixed(1)}"/>
     <text x="80" y="88" class="sc-num">${sc}</text><text x="80" y="110" class="sc-of">of 100</text></svg>
    <div class="sc-text"><p class="sc-k">Today's score</p><h2 id="scH">${grade}</h2><p class="sub">${sub}</p>
     <div class="sc-meta">${won ? `<span class="sc-tag gold">${medalIc} Medal earned</span>` : ''}${avg != null ? `<span class="sc-tag">7-day average ${avg}%</span>` : ''}${y != null && y !== sc ? `<span class="sc-tag">${sc > y ? '↑' : '↓'} ${Math.abs(sc - y)} on yesterday</span>` : ''}</div></div>
   </div>
   <div class="sc-parts" role="list" aria-label="What makes up your score">${P.map((p) => `<button class="sc-part" role="listitem" data-a="scoreJump" data-id="${p.id}" aria-label="${esc(p.label)}: ${Math.round(p.v * 100)}%. Go to card"><span class="sc-l">${esc(p.label)}</span><span class="sc-bar"><i style="width:${(p.v * 100).toFixed(0)}%"></i></span><b>${Math.round(p.v * 100)}%</b></button>`).join('')}</div>
   ${next.length ? `<div class="sc-next"><p class="sc-k">Next best steps</p><div class="pills">${next.map((p) => `<button class="pill small" data-a="scoreJump" data-id="${p.id}">${esc(p.next)}</button>`).join('')}</div></div>` : ''}
  </article>`;
}
function viewToday() {
  const cards = ST().cards.filter((c) => c.on && CARD_HTML[c.id]).map((c) => CARD_HTML[c.id]().replace('<article class="card', `<article id="card-${c.id}" class="card`)).join('');
  return scoreCard() + todayAgenda() + `<div class="grid">${cards}</div><div class="btns" style="margin-top:16px"><button class="pill" data-a="customize">Choose and reorder cards</button></div>`;
}
function afterToday() { if ($('dial')) { drawDial(dayOf(S()).sleep); bindDial(); } }

/* ---------- small drawings ---------- */
const moonIc = '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 15A8 8 0 0 1 9 4a8 8 0 1 0 11 11Z" fill="#fff"/></svg>';
const dropIc = '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2s7 8 7 13a7 7 0 0 1-14 0c0-5 7-13 7-13Z" fill="#fff"/></svg>';
const pillIc = '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="8" width="18" height="8" rx="4" transform="rotate(-35 12 12)" fill="#fff"/></svg>';
const clockIc = '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="13" r="8" fill="#fff"/><path d="M12 9v4l3 2M9 2h6" stroke="#b0186f" stroke-width="2" fill="none" stroke-linecap="round"/></svg>';
const scaleIc = '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="4" width="18" height="17" rx="5" fill="#fff"/><path d="M8 10a4 4 0 0 1 8 0" stroke="#b0186f" stroke-width="2" fill="none"/><path d="M12 10l1.5-2" stroke="#b0186f" stroke-width="2" stroke-linecap="round"/></svg>';
const smileIc = '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="#fff"/><path d="M8 14c2 2.5 6 2.5 8 0" stroke="#b0186f" stroke-width="2" fill="none" stroke-linecap="round"/><circle cx="9" cy="10" r="1.2" fill="#b0186f"/><circle cx="15" cy="10" r="1.2" fill="#b0186f"/></svg>';
const shoeIc = '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 15c0-4 1-9 4-9 2 0 2 3 4 4s7 1 9 3c1 1 1 3 0 4H4c-.6 0-1-.4-1-2Z" fill="#fff"/></svg>';
const medalIc = '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 2h8l-2 6h-4Z" fill="#fff" opacity=".7"/><circle cx="12" cy="15" r="6" fill="#fff"/></svg>';
const MOODS = ['Rough', 'Low', 'Okay', 'Good', 'Great'];
function face(n) {
  const curve = (n - 3) * 3.2;
  return `<svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="17" fill="url(#fg${n})"/><defs><radialGradient id="fg${n}" cx=".35" cy=".3"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="${['#c9a6ff', '#e7b6ff', '#ffc6e6', '#ffb0da', '#ff8fcf'][n - 1]}"/></radialGradient></defs><circle cx="14" cy="17" r="1.8" fill="#6d0a4a"/><circle cx="26" cy="17" r="1.8" fill="#6d0a4a"/><path d="M13 ${25 - curve / 2} Q20 ${25 + curve} 27 ${25 - curve / 2}" stroke="#6d0a4a" stroke-width="2.2" fill="none" stroke-linecap="round"/></svg>`;
}
const CAPS = [['#ffd6ec', '#ff7ac0'], ['#e2d4ff', '#9d7bff'], ['#d2f2ff', '#6cc6ff'], ['#ffe7bd', '#ffad4d'], ['#ccffe6', '#4fd59b']];
function capsule(c) {
  const [a, b] = CAPS[c % CAPS.length];
  return `<svg viewBox="0 0 100 62" aria-hidden="true"><ellipse cx="50" cy="55" rx="30" ry="4" fill="rgba(40,0,30,.3)"/><g transform="rotate(-28 50 30)"><rect x="18" y="18" width="64" height="26" rx="13" fill="${b}"/><path d="M50 18H31a13 13 0 0 0 0 26h19Z" fill="${a}"/><rect x="24" y="22" width="50" height="6" rx="3" fill="#fff" opacity=".6"/><rect x="18" y="18" width="64" height="26" rx="13" fill="none" stroke="#fff" stroke-opacity=".7"/></g></svg>`;
}
function glassSvg(lv) {
  const g = 'M18 14 L102 14 L93 150 Q92 158 84 158 L36 158 Q28 158 27 150 Z';
  return `<svg id="glass" viewBox="0 0 120 170" aria-hidden="true"><defs><clipPath id="gc"><path d="${g}"/></clipPath><linearGradient id="wgr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe6f5"/><stop offset="1" stop-color="#ff8fcf"/></linearGradient><linearGradient id="ggr" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity=".38"/><stop offset=".5" stop-color="#fff" stop-opacity=".05"/><stop offset="1" stop-color="#fff" stop-opacity=".25"/></linearGradient></defs>
  <ellipse cx="60" cy="163" rx="42" ry="5" fill="rgba(40,0,30,.4)"/><g clip-path="url(#gc)"><g id="wfill" style="transform:translateY(${((1 - lv) * 140).toFixed(1)}px)"><rect x="0" y="18" width="120" height="150" fill="url(#wgr)"/><ellipse cx="60" cy="18" rx="46" ry="5" fill="#fff" opacity=".6"/></g></g>
  <path d="${g}" fill="url(#ggr)" stroke="rgba(255,255,255,.85)" stroke-width="2"/><ellipse cx="60" cy="14" rx="42" ry="4" fill="none" stroke="#fff" stroke-opacity=".85" stroke-width="2"/><path d="M29 26 L37 140" stroke="#fff" stroke-opacity=".55" stroke-width="4" stroke-linecap="round"/></svg>`;
}
function spark(vals) {
  if (vals.length < 2) return '';
  const mn = Math.min(...vals), mx = Math.max(...vals), r = mx - mn || 1;
  const pts = vals.map((v, i) => `${(i / (vals.length - 1) * 200).toFixed(1)},${(36 - (v - mn) / r * 30).toFixed(1)}`).join(' ');
  return `<svg viewBox="0 0 200 40" preserveAspectRatio="none" style="width:100%;height:40px;display:block;margin-top:8px" aria-hidden="true"><polyline points="${pts}" fill="none" stroke="#fff" stroke-width="2" vector-effect="non-scaling-stroke" stroke-linejoin="round"/></svg>`;
}

/* ---------- sleep dial ---------- */
const CX = 150, CY = 172, R = 124, MIN = 3, MAX = 11;
const pt = (t, r) => { const a = Math.PI - t * Math.PI; return [CX + r * Math.cos(a), CY - r * Math.sin(a)]; };
const quality = (v) => { const st = ST(); return v < st.sleepMin - 1 ? 'poor' : v < st.sleepMin ? 'fair' : v <= st.sleepMax ? 'good' : 'long'; };
function drawDial(v) {
  const dial = $('dial'); if (!dial) return;
  const st = ST(), val = v ?? (st.sleepMin + st.sleepMax) / 2, t = (val - MIN) / (MAX - MIN);
  let s = '';
  for (let i = 0; i <= 96; i++) {
    const ti = i / 96, big = i % 12 === 0;
    const [a, b] = pt(ti, R - (big ? 22 : 15)), [c, d] = pt(ti, R);
    s += `<line x1="${a.toFixed(1)}" y1="${b.toFixed(1)}" x2="${c.toFixed(1)}" y2="${d.toFixed(1)}" class="${v != null && ti <= t + 1e-6 ? 'lit' : ''}${big ? ' big' : ''}"/>`;
  }
  [['Poor', st.sleepMin - 1.5], ['Fair', st.sleepMin - 0.5], ['Good', (st.sleepMin + st.sleepMax) / 2], ['Long', st.sleepMax + 1]].forEach(([l, h]) => {
    const [x, y] = pt(clamp((h - MIN) / (MAX - MIN), 0.04, 0.96), R + 18);
    s += `<text x="${x.toFixed(1)}" y="${(y + 5).toFixed(1)}" text-anchor="middle" class="zl">${l}</text>`;
  });
  [MIN, MAX].forEach((h) => { const [x, y] = pt((h - MIN) / (MAX - MIN), R - 34); s += `<text x="${x.toFixed(1)}" y="${(y + 4).toFixed(1)}" text-anchor="middle" class="hl">${h}h</text>`; });
  const td = dotText(fmtH(val)), sc = 6.2;
  s += `<g transform="translate(${(CX - td.w * sc / 2).toFixed(1)} ${CY - 68}) scale(${sc})" class="dots"${v == null ? ' opacity=".45"' : ''}>${td.s}</g><text x="${(CX + td.w * sc / 2 + 6).toFixed(1)}" y="${CY - 26}" class="unit">h</text>`;
  if (v == null) s += `<text x="${CX}" y="${CY + 2}" text-anchor="middle" class="hint">drag the dial</text>`;
  const [kx, ky] = pt(t, R - 7);
  s += `<circle cx="${kx.toFixed(1)}" cy="${ky.toFixed(1)}" r="13" class="knob${v == null ? ' ghost' : ''}"/>`;
  dial.innerHTML = s;
  dial.setAttribute('aria-valuenow', val);
  dial.setAttribute('aria-valuetext', v == null ? 'Not logged' : fmtH(val) + ' hours');
  const stt = $('sleepState'), rng = $('sleepRange');
  if (v == null) { stt.textContent = 'Not logged'; rng.textContent = 'How long did you sleep?'; return; }
  stt.textContent = v >= st.sleepMin && v <= st.sleepMax ? 'On track' : v < st.sleepMin ? 'Getting there' : 'A long one';
  const [wh, wm] = (st.wake || '06:30').split(':').map(Number);
  const bed = ((wh * 60 + wm - Math.round(v * 60)) % 1440 + 1440) % 1440;
  rng.textContent = `${pad(Math.floor(bed / 60))}:${pad(bed % 60)} to ${st.wake} · ${quality(v)}`;
}
function bindDial() {
  const dial = $('dial'); let drag = false, dv = null;
  const val = (e) => {
    const p = new DOMPoint(e.clientX, e.clientY).matrixTransform(dial.getScreenCTM().inverse());
    let a = Math.atan2(CY - p.y, p.x - CX); if (a < 0) a = p.x < CX ? Math.PI : 0;
    return Math.round((MIN + (1 - a / Math.PI) * (MAX - MIN)) * 4) / 4;
  };
  dial.addEventListener('pointerdown', (e) => { drag = true; dial.setPointerCapture(e.pointerId); dv = val(e); drawDial(dv); });
  dial.addEventListener('pointermove', (e) => { if (!drag) return; const v = val(e); if (v !== dv) { dv = v; drawDial(dv); } });
  const end = () => { if (!drag) return; drag = false; const v = dv; act((s) => { mutDay(s).sleep = v; }); };
  dial.addEventListener('pointerup', end); dial.addEventListener('pointercancel', end);
  dial.addEventListener('keydown', (e) => {
    const k = { ArrowRight: 0.25, ArrowUp: 0.25, ArrowLeft: -0.25, ArrowDown: -0.25 }[e.key]; if (!k) return;
    e.preventDefault(); act((s) => { const d = mutDay(s); d.sleep = clamp((d.sleep ?? 7.5) + k, MIN, MAX); });
  });
}

/* ---------- focus timer ---------- */
const timer = { mode: 'focus', total: 25 * 60, left: 25 * 60, endAt: 0, running: false };
const fmtClock = (sec) => `${Math.floor(sec / 60)}:${pad(Math.floor(sec % 60))}`;
function setTimerMode(m) { timer.mode = m; timer.total = timer.left = (m === 'focus' ? ST().focusLen : 5) * 60; timer.running = false; }
setInterval(() => {
  if (!timer.running) return;
  timer.left = Math.max(0, (timer.endAt - Date.now()) / 1000);
  const r = $('tRing'), tt = $('tRingT');
  if (r) { r.style.strokeDashoffset = (351.9 * (1 - timer.left / timer.total)).toFixed(1); tt.textContent = fmtClock(timer.left); }
  document.title = `${fmtClock(timer.left)} · Ifru's planner`;
  if (timer.left <= 0) {
    timer.running = false; document.title = 'Ifru\'s planner';
    if (timer.mode === 'focus') {
      const mins = Math.round(timer.total / 60);
      act((s) => { mutDay(s).focus += mins; });
      toast(`Lovely work. ${mins} minutes added to today's study.`);
      setTimerMode('break');
    } else { toast('Break over. Ready for another block?'); setTimerMode('focus'); }
    render();
  }
}, 500);

/* ================= WEEK / CALENDAR ================= */
let wk = 0;
const H0 = 6, H1 = 23, RH = 44;
function eventsOn(date) {
  const i = wd(date);
  return S().events.filter((e) => (e.date === date || (e.days && e.days.length && e.days.includes(i) && (!e.from || e.from <= date) && (!e.until || e.until >= date))) && !(e.skip || []).includes(date))
    .sort((a, b) => a.time.localeCompare(b.time));
}
const guessKind = (t) => /ward|clinic|placement|theatre|surgery|round|gp|hospital|bedside|clerk/i.test(t) ? 'placement' : /teach|lecture|tutorial|seminar|cbl|pbl|sim/i.test(t) ? 'teaching' : /on.?call|night|shift/i.test(t) ? 'oncall' : /exam|osce|test|quiz|mock/i.test(t) ? 'exam' : /study|revis|anki|qbank|question/i.test(t) ? 'study' : 'personal';
const QA_SUGG = ['ward round every mon tue wed 8am', 'teaching thu 2pm', 'on call sat 8am', 'clinic wed 1:30pm', 'OSCE practice fri 5pm', 'gym every tue thu 6pm'];
function viewWeek() {
  const m0 = addDays(monday(new Date()), wk * 7), end = addDays(m0, 6), t = today();
  const rots = S().rotations.filter((r) => r.start <= ymd(end) && r.end >= ymd(m0));
  let h = '<div></div>';
  for (let i = 0; i < 7; i++) { const d = addDays(m0, i); h += `<div class="dh${ymd(d) === t ? ' now' : ''}">${DAYS[i]}<b>${d.getDate()}</b></div>`; }
  h += `<div class="hours" style="height:${(H1 - H0) * RH}px">${Array.from({ length: H1 - H0 - 1 }, (_, k) => `<span style="top:${(k + 1) * RH}px">${pad(H0 + k + 1)}</span>`).join('')}</div>`;
  for (let i = 0; i < 7; i++) {
    const ds = ymd(addDays(m0, i)), evs = eventsOn(ds);
    const placed = [];
    let inner = '';
    evs.forEach((e) => {
      const [hh, mm] = e.time.split(':').map(Number), st = hh * 60 + mm, dur = e.dur || 60;
      const lane = placed.filter((p) => st < p.end).length; placed.push({ end: st + dur });
      const top = clamp((st / 60 - H0) * RH, 0, (H1 - H0 - 0.5) * RH), ht = Math.max(RH * dur / 60 - 3, 24);
      const ov = evs.some((o) => o !== e && Math.abs(o.time.localeCompare(e.time)) >= 0 && overlaps(o, e));
      inner += `<button class="ev" data-a="editEvent" data-id="${esc(e.id)}" data-date="${ds}" style="top:${top + 1}px;height:${ht}px;background:${kindOf(e.kind)[2]};${ov ? `left:${lane % 2 ? '50%' : '3px'};right:${lane % 2 ? '3px' : '50%'}` : ''}"><b>${esc(e.title)}</b>${esc(e.time)}</button>`;
    });
    if (wk === 0 && ds === t) { const n = new Date(), x = n.getHours() + n.getMinutes() / 60; if (x >= H0 && x <= H1) inner += `<div class="nowline" style="top:${((x - H0) * RH).toFixed(0)}px"></div>`; }
    h += `<div class="col${ds === t ? ' now' : ''}" data-day="${ds}" style="height:${(H1 - H0) * RH}px">${inner}</div>`;
  }
  const used = new Set(S().events.map((x) => x.src));
  return `<div class="card" style="margin-bottom:16px"><div class="ch">Add to your week</div>
   <form class="add" data-f="quickEvent" style="margin-top:0"><input name="t" placeholder="Type it like you'd say it: ward round Tue 8am" aria-label="New event" autocomplete="off"><button class="pill solid">Add</button></form>
   <p class="sub" id="qaMsg" style="margin-top:8px">Write "every" for things that repeat. Tap an empty space in the calendar to add at that time.</p>
   <div class="pills" style="margin-top:8px">${QA_SUGG.filter((q) => !used.has(q)).map((q) => `<button class="pill ghost small" data-a="qa" data-id="${esc(q)}">${esc(q)}</button>`).join('')}</div></div>
  <div class="card"><div class="wkhead"><button class="round" data-a="wk" data-id="-1" aria-label="Previous week">‹</button><h2>${m0.getMonth() === end.getMonth() ? `${MON[m0.getMonth()]} ${m0.getDate()} – ${end.getDate()}` : `${MON[m0.getMonth()]} ${m0.getDate()} – ${MON[end.getMonth()]} ${end.getDate()}`}</h2><button class="round" data-a="wk" data-id="1" aria-label="Next week">›</button>${wk ? '<button class="pill" data-a="wk" data-id="0">This week</button>' : ''}<span class="end pills" style="margin-left:auto">${EVENT_KINDS.map(([, l, c]) => `<span class="pill small" style="border-color:${c}"><i style="width:10px;height:10px;border-radius:50%;background:${c}"></i>${l}</span>`).join('')}</span></div>
   ${rots.length ? `<div class="rotband">${rots.map((r) => `<span class="pill small on">${esc(r.name)} · until ${fmtDate(r.end)}</span>`).join('')}</div>` : ''}
   <div class="scroll"><div class="cal" id="cal">${h}</div></div></div>`;
}
const toMin = (e) => { const [h, m] = e.time.split(':').map(Number); return h * 60 + m; };
const overlaps = (a, b) => toMin(a) < toMin(b) + (b.dur || 60) && toMin(b) < toMin(a) + (a.dur || 60);
function afterWeek() {
  const cal = $('cal'); if (!cal) return;
  cal.addEventListener('click', (e) => {
    if (e.target.closest('.ev')) return;
    const col = e.target.closest('.col'); if (!col) return;
    const y = e.clientY - col.getBoundingClientRect().top, mins = Math.round((H0 + y / RH) * 2) / 2;
    eventEditor(null, { date: col.dataset.day, time: `${pad(Math.floor(mins))}:${mins % 1 ? '30' : '00'}` });
  });
}
function eventEditor(id, preset = {}, occDate) {
  const e = S().events.find((x) => x.id === id);
  const v = e ? clone(e) : { title: '', kind: 'personal', time: '09:00', dur: 60, date: preset.date || today(), days: [], ...preset };
  const rep = v.days && v.days.length;
  openEditor({
    title: e ? 'Edit event' : 'New event',
    fields: [
      { k: 'title', label: 'What', value: v.title, req: true, ph: 'Ward round' },
      { k: 'kind', label: 'Type', type: 'kind', value: v.kind || 'personal' },
      { k: 'date', label: rep ? 'Starts on' : 'Date', type: 'date', value: v.date || v.from || today() },
      { k: 'time', label: 'Time', type: 'time', value: v.time },
      { k: 'dur', label: 'Length (minutes)', type: 'number', value: v.dur || 60, min: 5, step: 5 },
      { k: 'days', label: 'Repeats every week on', type: 'days', value: v.days || [] },
      { k: 'until', label: 'Repeat until (optional)', type: 'date', value: v.until || '' },
      { k: 'notes', label: 'Notes', type: 'textarea', value: v.notes || '', rows: 2 },
    ],
    save: (f) => {
      if (!f.time) return { error: 'Add a time.' };
      act((s) => {
        const ev = e ? s.events.find((x) => x.id === id) : { id: uid() };
        Object.assign(ev, { title: f.title.slice(0, 80), kind: f.kind, time: f.time, dur: clamp(Math.round(f.dur || 60), 5, 1440), notes: f.notes.slice(0, 1000) });
        if (f.days.length) { ev.days = f.days; ev.from = f.date || today(); ev.until = f.until || null; delete ev.date; }
        else { ev.date = f.date || today(); delete ev.days; delete ev.from; delete ev.until; }
        if (!e) s.events.push(ev);
      });
    },
    del: e ? () => act((s) => { s.events = s.events.filter((x) => x.id !== id); }) : null,
    extra: e && rep && occDate ? `<button type="button" class="pill small" id="skipOne">Skip just ${fmtDate(occDate)}</button>` : '',
  });
  const sk = $('skipOne');
  if (sk) sk.onclick = () => { act((s) => { const ev = s.events.find((x) => x.id === id); ev.skip = [...(ev.skip || []), occDate]; }); $('dlg').close(); };
}

/* ================= STUDY ================= */
let topicSort = 'need';
function viewStudy() {
  const s = S(), st = ST(), t = today();
  const last = (n) => [...Array(n)].map((_, i) => ymd(addDays(new Date(), -i))).reverse();
  const d30 = last(30).map((d) => dayOf(s, d));
  const q30 = d30.reduce((a, d) => a + d.q, 0), r30 = d30.reduce((a, d) => a + d.qRight, 0);
  const q7 = last(7).reduce((a, d) => a + dayOf(s, d).q, 0);
  let sk = 0; for (let i = 0; ; i++) { const d = dayOf(s, ymd(addDays(new Date(), -i))); if (d.q || d.focus || d.anki) sk++; else if (i) break; if (i > 400) break; }
  const exams = s.exams.slice().sort((a, b) => a.date.localeCompare(b.date));
  const pri = (x) => (x.conf || 0) * 1000 - (x.last ? daysBetween(x.last, t) : 999);
  const topics = s.topics.slice().sort(topicSort === 'need' ? (a, b) => pri(a) - pri(b) : (a, b) => a.name.localeCompare(b.name));
  const bars = last(14);
  const maxQ = Math.max(st.qGoal, ...bars.map((d) => dayOf(s, d).q));
  return `<div class="kpis" style="margin-bottom:16px">
    <div class="kpi"><b>${dayOf(s).q}</b><span>questions today</span></div><div class="kpi"><b>${q7}</b><span>questions this week</span></div>
    <div class="kpi"><b>${q30 ? Math.round(r30 / q30 * 100) + '%' : '–'}</b><span>correct, last 30 days</span></div><div class="kpi"><b>${sk}</b><span>day study streak</span></div>
    <div class="kpi"><b>${(last(7).reduce((a, d) => a + dayOf(s, d).focus, 0) / 60).toFixed(1)}</b><span>study hours this week</span></div></div>
  <div class="cols"><div class="stack">
   <article class="card"><div class="ch">Exams<span class="end"><button class="pill small" data-a="newExam">Add</button></span></div>
    <div class="list">${exams.map((e) => { const n = daysBetween(t, e.date); return `<div class="row"><div class="grow"><b>${esc(e.name)}</b><small>${fmtDay(e.date)}${e.notes ? ' · ' + esc(e.notes) : ''}</small></div><span class="big" style="font-size:28px">${n < 0 ? 'done' : n}${n >= 0 ? '<small>days</small>' : ''}</span>${editBtn('editExam', e.id, e.name)}</div>`; }).join('') || '<p class="empty">Add your OSCEs, written papers and mocks to see a countdown.</p>'}</div></article>
   <article class="card"><div class="ch">${esc(st.qbank)}<span class="end"><button class="pill small solid" data-a="logStudy">Log a block</button></span></div>
    <div class="vbars" aria-label="Questions per day, last 14 days">${bars.map((d) => { const x = dayOf(s, d); return `<div title="${fmtDate(d)}: ${x.q} questions"><span>${x.q || ''}</span><i class="${x.q < st.qGoal ? 'low' : ''}" style="height:${(x.q / maxQ * 100).toFixed(0)}%"></i>${DAYS[wd(d)][0]}</div>`; }).join('')}</div>
    <p class="sub" style="margin-top:6px">Last 14 days. Bright bars hit your goal of ${st.qGoal} a day.</p></article>
   <article class="card"><div class="ch">Revise next</div>
    <div class="list">${s.topics.slice().sort((a, b) => pri(a) - pri(b)).slice(0, 3).map((x) => `<div class="row"><div class="grow">${esc(x.name)}<small>${x.conf ? ['', 'Not confident', 'Getting there', 'Confident'][x.conf] : 'Not started'} · ${x.last ? 'revised ' + relDay(x.last) : 'never revised'}</small></div><button class="pill small" data-a="revised" data-id="${esc(x.id)}">Revised today</button></div>`).join('') || '<p class="empty">Add topics below.</p>'}</div></article>
  </div>
  <article class="card"><div class="ch">Topics<span class="end"><button class="pill small${topicSort === 'need' ? ' on' : ''}" data-a="topicSort" data-id="need">Needs work first</button><button class="pill small${topicSort === 'az' ? ' on' : ''}" data-a="topicSort" data-id="az">A to Z</button></span></div>
   <p class="sub" style="margin-bottom:10px">Rate each one: 1 not confident, 2 getting there, 3 confident.</p>
   <div class="rag">${topics.map((x) => `<div class="topic"><div class="grow"><button data-a="editTopic" data-id="${esc(x.id)}" style="background:none;border:0;padding:0;text-align:left;color:#fff;font-size:15px">${esc(x.name)}</button><small class="sub" style="display:block;font-size:12px">${x.last ? relDay(x.last) : 'not yet'}</small></div><div class="conf">${[1, 2, 3].map((c) => `<button class="c${c}${x.conf === c ? ' on' : ''}" data-a="conf" data-id="${esc(x.id)}|${c}" aria-label="${esc(x.name)}: ${['not confident', 'getting there', 'confident'][c - 1]}" aria-pressed="${x.conf === c}">${c}</button>`).join('')}</div></div>`).join('')}</div>
   <form class="add" data-f="addTopic"><input name="n" placeholder="Add a topic, e.g. Heart failure" aria-label="Topic" autocomplete="off"><button class="pill">Add</button></form></article></div>`;
}
function studyEditor() {
  const d = dayOf(S());
  openEditor({
    title: 'Log a study block', intro: 'Numbers add to today\'s totals.',
    fields: [{ k: 'q', label: 'Questions done', type: 'number', min: 0, value: '' }, { k: 'r', label: 'Of those, correct', type: 'number', min: 0, value: '' },
      { k: 'a', label: 'Anki reviews', type: 'number', min: 0, value: '' }, { k: 'm', label: 'Minutes studied', type: 'number', min: 0, value: '' },
      { k: 'note', type: 'note', text: `Today so far: ${d.q} questions, ${d.qRight} correct, ${d.anki} reviews, ${d.focus} minutes.` },
      { k: 'reset', label: 'Replace today\'s totals instead of adding', type: 'check', value: false }],
    save: (f) => {
      const q = Math.max(0, Math.round(f.q || 0)), r = Math.max(0, Math.round(f.r || 0));
      if (r > q && !f.reset) return { error: 'Correct answers can\'t be more than questions done.' };
      act((s) => {
        const x = mutDay(s);
        if (f.reset) { x.q = q; x.qRight = Math.min(r, q); x.anki = Math.round(f.a || 0); x.focus = Math.round(f.m || 0); }
        else { x.q += q; x.qRight += r; x.anki += Math.round(f.a || 0); x.focus += Math.round(f.m || 0); }
      });
    },
  });
}
function examEditor(id) {
  const e = S().exams.find((x) => x.id === id) || { name: '', date: '', notes: '' };
  openEditor({
    title: id ? 'Edit exam' : 'New exam',
    fields: [{ k: 'name', label: 'Exam', value: e.name, req: true, ph: 'End of year OSCE' }, { k: 'date', label: 'Date', type: 'date', value: e.date, req: true }, { k: 'notes', label: 'Notes', value: e.notes || '', ph: 'Stations, venue…' }],
    save: (f) => act((s) => { if (id) Object.assign(s.exams.find((x) => x.id === id), f); else s.exams.push({ id: uid(), ...f }); }),
    del: id ? () => act((s) => { s.exams = s.exams.filter((x) => x.id !== id); }) : null,
  });
}

/* ================= PLACEMENT ================= */
const ROT_SUGG = ['General medicine', 'General surgery', 'Paediatrics', 'Obstetrics & gynaecology', 'Psychiatry', 'General practice'];
const currentRotation = () => { const t = today(); return S().rotations.find((r) => r.start <= t && r.end >= t); };
function viewPlacement() {
  const s = S(), t = today(), rots = s.rotations.slice().sort((a, b) => a.start.localeCompare(b.start));
  const cur = currentRotation();
  const doneSk = s.skills.filter((k) => k.signed).length;
  const cases = s.cases.slice().sort((a, b) => b.date.localeCompare(a.date));
  const have = new Set(rots.map((r) => r.name));
  return `<div class="cols"><div class="stack">
   <article class="card"><div class="ch">${icon('placement', 20)} Rotations<span class="end"><button class="pill small" data-a="newRot">Add</button></span></div>
    ${cur ? `<p class="sub">Now</p><p style="font-size:22px">${esc(cur.name)}</p><p class="sub">${cur.site ? esc(cur.site) + ' · ' : ''}${cur.lead ? 'Supervisor ' + esc(cur.lead) + ' · ' : ''}${fmtDate(cur.start)} to ${fmtDate(cur.end)}</p><div class="bar"><i style="width:${clamp(daysBetween(cur.start, t) / Math.max(1, daysBetween(cur.start, cur.end)) * 100, 0, 100)}%"></i></div>` : ''}
    <div class="list" style="margin-top:8px">${rots.map((r) => `<div class="row"><div class="grow">${esc(r.name)}<small>${fmtDay(r.start)} to ${fmtDay(r.end)}${r.site ? ' · ' + esc(r.site) : ''}${r.end < t ? ' · done' : r.start > t ? ' · starts ' + relDay(r.start) : ''}</small></div>${editBtn('editRot', r.id, r.name)}</div>`).join('') || '<p class="empty">Add your Year 3 rotations to see where you are each week.</p>'}</div>
    <div class="pills" style="margin-top:10px">${ROT_SUGG.filter((n) => !have.has(n)).map((n) => `<button class="pill ghost small" data-a="newRot" data-id="${esc(n)}">+ ${esc(n)}</button>`).join('')}</div></article>
   <article class="card"><div class="ch">Case log<span class="end"><button class="pill small solid" data-a="newCase">Log a case</button></span></div>
    <p class="note" style="margin-bottom:8px">Keep it anonymous: no names, dates of birth, hospital numbers or anything that could identify a patient.</p>
    <div class="kpis" style="margin-bottom:10px"><div class="kpi"><b>${cases.length}</b><span>cases logged</span></div><div class="kpi"><b>${cases.filter((c) => daysBetween(c.date, t) < 7).length}</b><span>this week</span></div></div>
    <div class="list">${cases.slice(0, 30).map((c) => `<div class="row"><div class="grow">${esc(c.title)}<small>${fmtDate(c.date)}${c.spec ? ' · ' + esc(c.spec) : ''}${c.learn ? ' · ' + esc(c.learn.slice(0, 90)) : ''}</small></div>${editBtn('editCase', c.id, c.title)}</div>`).join('') || '<p class="empty">Log patients you clerk or present, with one learning point each.</p>'}</div></article>
  </div>
  <article class="card"><div class="ch">Clinical skills logbook<span class="end sub">${doneSk} of ${s.skills.length} signed off</span></div>
   <div class="bar"><i style="width:${s.skills.length ? doneSk / s.skills.length * 100 : 0}%"></i></div>
   <div class="list">${s.skills.map((k) => `<div class="row"><div class="grow">${esc(k.name)}<small>${k.log.length} done${k.target ? ` of ${k.target}` : ''}${k.log.length ? ' · last ' + relDay(k.log[k.log.length - 1]) : ''}${k.signed ? ' · signed off' : ''}</small><div class="dotrow" style="margin-top:4px">${[...Array(Math.max(k.target || 0, Math.min(k.log.length, 12)))].map((_, i) => `<i class="${i < k.log.length ? 'on' : ''}"></i>`).join('')}</div></div>
    <button class="pill small" data-a="skillPlus" data-id="${esc(k.id)}">+1 today</button><button class="pill small${k.signed ? ' on' : ''}" data-a="skillSign" data-id="${esc(k.id)}" aria-pressed="${!!k.signed}">${k.signed ? 'Signed' : 'Sign off'}</button>${editBtn('editSkill', k.id, k.name)}</div>`).join('')}</div>
   <form class="add" data-f="addSkill"><input name="n" placeholder="Add a skill" aria-label="Skill" autocomplete="off"><input name="t" type="number" min="0" max="99" value="3" aria-label="Target" style="flex:0 1 90px"><button class="pill">Add</button></form></article></div>`;
}
function rotEditor(id, name) {
  const r = S().rotations.find((x) => x.id === id) || { name: name || '', site: '', lead: '', start: today(), end: ymd(addDays(new Date(), 41)), notes: '' };
  openEditor({
    title: id ? 'Edit rotation' : 'New rotation',
    fields: [{ k: 'name', label: 'Specialty', value: r.name, req: true }, { k: 'site', label: 'Hospital or practice', value: r.site }, { k: 'lead', label: 'Supervisor', value: r.lead },
      { k: 'start', label: 'Starts', type: 'date', value: r.start, req: true }, { k: 'end', label: 'Ends', type: 'date', value: r.end, req: true }, { k: 'notes', label: 'Notes', type: 'textarea', value: r.notes, rows: 2 }],
    save: (f) => { if (f.end < f.start) return { error: 'The end date is before the start date.' }; act((s) => { if (id) Object.assign(s.rotations.find((x) => x.id === id), f); else s.rotations.push({ id: uid(), ...f }); }); },
    del: id ? () => act((s) => { s.rotations = s.rotations.filter((x) => x.id !== id); }) : null,
  });
}
function caseEditor(id) {
  const c = S().cases.find((x) => x.id === id) || { title: '', spec: (currentRotation() || {}).name || '', learn: '', date: today() };
  openEditor({
    title: id ? 'Edit case' : 'Log a case', intro: 'No names or identifiers. Describe the case, not the person.',
    fields: [{ k: 'title', label: 'Presentation', value: c.title, req: true, ph: '68M, chest pain, NSTEMI' }, { k: 'spec', label: 'Specialty', value: c.spec }, { k: 'date', label: 'Date', type: 'date', value: c.date },
      { k: 'learn', label: 'What I learned', type: 'textarea', value: c.learn, rows: 3 }],
    save: (f) => act((s) => { if (id) Object.assign(s.cases.find((x) => x.id === id), f); else s.cases.push({ id: uid(), ...f, date: f.date || today() }); }),
    del: id ? () => act((s) => { s.cases = s.cases.filter((x) => x.id !== id); }) : null,
  });
}
function skillEditor(id) {
  const k = S().skills.find((x) => x.id === id);
  openEditor({
    title: 'Edit skill',
    fields: [{ k: 'name', label: 'Skill', value: k.name, req: true }, { k: 'target', label: 'Target number', type: 'number', min: 0, value: k.target }, { k: 'signed', label: 'Signed off', type: 'check', value: k.signed },
      { k: 'log', label: 'Dates done (one per line)', type: 'textarea', value: k.log.join('\n'), rows: 4 }],
    save: (f) => {
      const log = f.log.split(/\s+/).filter((x) => /^\d{4}-\d{2}-\d{2}$/.test(x)).sort();
      act((s) => Object.assign(s.skills.find((x) => x.id === id), { name: f.name, target: Math.max(0, Math.round(f.target || 0)), signed: f.signed, log }));
    },
    del: () => act((s) => { s.skills = s.skills.filter((x) => x.id !== id); }),
  });
}

/* ================= TASKS ================= */
let taskFilter = 'today';
const taskSort = (a, b) => (b.pri ? 1 : 0) - (a.pri ? 1 : 0) || (a.due || '9').localeCompare(b.due || '9');
function taskRow(x) {
  const t = today(), over = x.due && x.due < t && !x.done;
  return `<div class="row"><button class="check" data-a="task" data-id="${esc(x.id)}" aria-pressed="${!!x.done}"><i>${TICK}</i><span class="lbl">${x.pri ? '<b style="color:var(--rose)">! </b>' : ''}${esc(x.title)}${x.due ? `<small${over ? ' class="warn"' : ''}>${over ? 'overdue · ' : ''}${relDay(x.due)}</small>` : ''}</span></button>${editBtn('editTask', x.id, x.title)}</div>`;
}
function viewTasks() {
  const t = today(), all = S().tasks;
  const f = { today: (x) => !x.done && x.due && x.due <= t, upcoming: (x) => !x.done && x.due && x.due > t, anytime: (x) => !x.done && !x.due, done: (x) => x.done }[taskFilter];
  const list = all.filter(f).sort(taskFilter === 'done' ? (a, b) => String(b.done).localeCompare(String(a.done)) : taskSort);
  const counts = { today: all.filter((x) => !x.done && x.due && x.due <= t).length, upcoming: all.filter((x) => !x.done && x.due && x.due > t).length, anytime: all.filter((x) => !x.done && !x.due).length, done: all.filter((x) => x.done).length };
  return `<article class="card"><form class="add" data-f="addTask" style="margin-top:0"><input name="t" placeholder="e.g. Finish e-portfolio reflection fri" aria-label="New task" autocomplete="off"><label class="pill" style="gap:8px"><input type="checkbox" name="p"> Important</label><button class="pill solid">Add</button></form>
   <p class="sub" style="margin:8px 0 14px">Add a day or date in the text and it becomes the due date.</p>
   <div class="tabs">${[['today', 'Today'], ['upcoming', 'Upcoming'], ['anytime', 'Anytime'], ['done', 'Done']].map(([k, l]) => `<button class="pill${taskFilter === k ? ' on' : ''}" data-a="taskFilter" data-id="${k}">${l} · ${counts[k]}</button>`).join('')}</div>
   <div class="list">${list.map(taskRow).join('') || `<p class="empty">${taskFilter === 'today' ? 'Nothing due. Lovely.' : 'Nothing here.'}</p>`}</div>
   ${taskFilter === 'done' && counts.done ? '<div class="btns"><button class="pill danger" data-a="clearDone">Clear done tasks</button></div>' : ''}</article>`;
}
function addTaskFrom(text, pri) {
  const r = parseWhen(text, { needTime: false });
  if (r.err) { toast(r.err); return; }
  act((s) => s.tasks.push({ id: uid(), title: r.title.slice(0, 120), due: r.date || (taskFilter === 'today' || view === 'today' ? today() : null), pri: !!pri, done: false }));
}
function taskEditor(id) {
  const x = S().tasks.find((y) => y.id === id);
  openEditor({
    title: 'Edit task',
    fields: [{ k: 'title', label: 'Task', value: x.title, req: true }, { k: 'due', label: 'Due', type: 'date', value: x.due || '' }, { k: 'pri', label: 'Important', type: 'check', value: x.pri }, { k: 'notes', label: 'Notes', type: 'textarea', value: x.notes || '', rows: 3 }],
    save: (f) => act((s) => Object.assign(s.tasks.find((y) => y.id === id), { title: f.title, due: f.due || null, pri: f.pri, notes: f.notes })),
    del: () => act((s) => { s.tasks = s.tasks.filter((y) => y.id !== id); }),
  });
}

/* ================= HABITS ================= */
function streak(h) {
  const s = S(); let n = 0;
  for (let i = 0; i < 400; i++) {
    const d = ymd(addDays(new Date(), -i));
    if (!(h.days || []).includes(wd(d))) continue;
    if (dayOf(s, d).habits[h.id]) n++; else if (i > 0) break;
  }
  return n;
}
function viewHabits() {
  const s = S(), t = today(), m0 = monday(new Date());
  const hs = s.habits.filter((h) => !h.archived), arch = s.habits.filter((h) => h.archived);
  const heat = (h) => { const start = addDays(monday(new Date()), -77); let o = ''; for (let i = 0; i < 84; i++) { const d = ymd(addDays(start, i)); const on = dayOf(s, d).habits[h.id]; o += `<i style="${d > t ? 'opacity:.2' : on ? 'background:#fff;box-shadow:0 0 6px rgba(255,255,255,.7)' : ''}" title="${fmtDate(d)}"></i>`; } return o; };
  return `<article class="card"><div class="ch">Your habits<span class="end sub">Tap a day to tick it, past days too</span></div>
   ${hs.map((h, idx) => `<div class="habit"><div class="hd"><b style="flex:1">${esc(h.name)}</b><span class="streak">${streak(h)} day streak</span><span class="pill small">${esc(h.group || 'Other')}</span>
     <button class="iconbtn" data-a="habitMove" data-id="${esc(h.id)}|-1" aria-label="Move up"${idx ? '' : ' disabled'}>↑</button><button class="iconbtn" data-a="habitMove" data-id="${esc(h.id)}|1" aria-label="Move down"${idx < hs.length - 1 ? '' : ' disabled'}>↓</button>${editBtn('editHabit', h.id, h.name)}</div>
     <div class="week7">${DAYS.map((dn, i) => { const d = ymd(addDays(m0, i)), act2 = (h.days || []).includes(i); return `<button class="${dayOf(s, d).habits[h.id] ? 'on' : ''}${act2 ? '' : ' off'}" data-a="habitDay" data-id="${esc(h.id)}|${d}"${d > t ? ' disabled' : ''} aria-label="${esc(h.name)} on ${fmtDate(d)}">${dn.slice(0, 2)}</button>`; }).join('')}</div>
     <div class="scroll"><div class="heat" aria-label="Last 12 weeks">${heat(h)}</div></div></div>`).join('') || '<p class="empty">No habits yet.</p>'}
   <form class="add" data-f="addHabit"><input name="n" placeholder="New habit, e.g. Ten minutes of Anki before bed" aria-label="Habit" autocomplete="off"><input name="g" placeholder="Group" aria-label="Group" list="hgroups" style="flex:0 1 140px"><datalist id="hgroups">${[...new Set(s.habits.map((h) => h.group))].map((g) => `<option value="${esc(g)}">`).join('')}</datalist><button class="pill">Add</button></form>
   ${arch.length ? `<p class="sub" style="margin-top:14px">Paused: ${arch.map((h) => `<button class="pill small" data-a="editHabit" data-id="${esc(h.id)}">${esc(h.name)}</button>`).join(' ')}</p>` : ''}</article>`;
}
function habitEditor(id) {
  const h = S().habits.find((x) => x.id === id);
  openEditor({
    title: 'Edit habit',
    fields: [{ k: 'name', label: 'Habit', value: h.name, req: true }, { k: 'group', label: 'Group', value: h.group }, { k: 'days', label: 'On these days', type: 'days', value: h.days }, { k: 'archived', label: 'Pause this habit', type: 'check', value: h.archived }],
    save: (f) => { if (!f.days.length) return { error: 'Pick at least one day.' }; act((s) => Object.assign(s.habits.find((x) => x.id === id), f)); },
    del: () => act((s) => { s.habits = s.habits.filter((x) => x.id !== id); }),
  });
}

/* ================= BODY ================= */
let wRange = 90, wro = null;
const sortedWeights = () => S().weights.slice().sort((a, b) => a.date.localeCompare(b.date));
function viewBody() {
  const s = S(), st = ST(), ws = sortedWeights(), last = ws[ws.length - 1], first = ws[0], t = today();
  const bmi = last && st.height ? last.kg / ((st.height / 100) ** 2) : null;
  const ago = (n) => ws.filter((w) => w.date <= ymd(addDays(new Date(), -n))).pop();
  const ch = (n) => { const w = ago(n); return last && w ? wDisp(last.kg - w.kg) : null; };
  const fmtCh = (v) => (v == null ? '–' : (v > 0 ? '+' : '') + v.toFixed(1));
  const last14 = [...Array(14)].map((_, i) => ymd(addDays(new Date(), i - 13)));
  const sleepMax = 11, stepMax = Math.max(st.stepGoal, ...last14.map((d) => dayOf(s, d).steps));
  const wkStart = ymd(monday(new Date())), prevStart = ymd(addDays(monday(new Date()), -7));
  const mins = (a, b) => s.workouts.filter((w) => w.date >= a && w.date < b).reduce((x, w) => x + w.min, 0);
  return `<div class="kpis" style="margin-bottom:16px"><div class="kpi"><b>${last ? fmtW(last.kg, false) : '–'}</b><span>${st.units} now</span></div><div class="kpi"><b>${fmtCh(ch(7))}</b><span>${st.units} in 7 days</span></div><div class="kpi"><b>${fmtCh(ch(30))}</b><span>${st.units} in 30 days</span></div>
   <div class="kpi"><b>${first && last ? fmtCh(wDisp(last.kg - first.kg)) : '–'}</b><span>${st.units} since first log</span></div><div class="kpi"><b>${st.weightGoal ? fmtW(st.weightGoal, false) : '–'}</b><span>goal (${st.units})</span></div>${bmi ? `<div class="kpi"><b>${bmi.toFixed(1)}</b><span>BMI</span></div>` : ''}</div>
  <article class="card" style="margin-bottom:16px"><div class="ch">Weight<span class="end">${[[30, '30 days'], [90, '90 days'], [365, '1 year'], [0, 'All']].map(([n, l]) => `<button class="pill small${wRange === n ? ' on' : ''}" data-a="wRange" data-id="${n}">${l}</button>`).join('')}</span></div>
   <svg class="chart" id="wchart" role="img" aria-label="Weight over time"></svg>
   <form class="add" data-f="addWeight"><input name="d" type="date" value="${t}" max="${t}" aria-label="Date"><input name="w" type="number" step="0.1" min="20" max="400" inputmode="decimal" placeholder="Weight (${st.units})" aria-label="Weight" required><button class="pill solid">Log weight</button><button type="button" class="pill" data-a="weightGoal">${st.weightGoal ? 'Change goal' : 'Set a goal'}</button></form>
   <details style="margin-top:12px"><summary class="sub" style="cursor:pointer">All entries (${ws.length})</summary><div class="list">${ws.slice().reverse().map((w) => `<div class="row"><div class="grow">${fmtW(w.kg)}<small>${fmtDay(w.date)}${w.note ? ' · ' + esc(w.note) : ''}</small></div>${editBtn('editWeight', w.id, 'entry')}</div>`).join('')}</div></details></article>
  <div class="cols">
   <article class="card"><div class="ch">Sleep, last 14 nights</div><div class="vbars">${last14.map((d) => { const v = dayOf(s, d).sleep; return `<div title="${fmtDate(d)}: ${v == null ? 'not logged' : fmtH(v) + ' h'}"><span>${v == null ? '' : fmtH(v)}</span><i class="${v == null || v < st.sleepMin ? 'low' : ''}" style="height:${v == null ? 0 : (v / sleepMax * 100).toFixed(0)}%"></i>${DAYS[wd(d)][0]}</div>`; }).join('')}</div></article>
   <article class="card"><div class="ch">Steps, last 14 days</div><div class="vbars">${last14.map((d) => { const v = dayOf(s, d).steps; return `<div title="${fmtDate(d)}: ${v.toLocaleString('en')} steps"><span>${v ? (v / 1000).toFixed(1) + 'k' : ''}</span><i class="${v < st.stepGoal ? 'low' : ''}" style="height:${(v / stepMax * 100).toFixed(0)}%"></i>${DAYS[wd(d)][0]}</div>`; }).join('')}</div></article>
   <article class="card full" style="grid-column:1/-1"><div class="ch">Workouts<span class="end sub">${mins(wkStart, '9999')} min this week · ${mins(prevStart, wkStart)} last week</span></div>
    <form class="add" data-f="addWorkout" style="margin-top:0"><select name="ty" aria-label="Type">${['Gym', 'Run', 'Walk', 'Pilates', 'Yoga', 'Swim', 'Dance', 'Cycle', 'Other'].map((x) => `<option>${x}</option>`).join('')}</select><input name="m" type="number" min="1" max="600" placeholder="Minutes" aria-label="Minutes" required><input name="d" type="date" value="${t}" max="${t}" aria-label="Date"><button class="pill solid">Add</button></form>
    <div class="list" style="margin-top:8px">${s.workouts.slice().sort((a, b) => b.date.localeCompare(a.date)).slice(0, 12).map((w) => `<div class="row"><div class="grow">${esc(w.type)} · ${w.min} min<small>${fmtDate(w.date)}</small></div><button class="iconbtn" data-a="delWorkout" data-id="${esc(w.id)}" aria-label="Delete workout">×</button></div>`).join('') || '<p class="empty">No workouts logged yet.</p>'}</div></article></div>`;
}
function drawWeight() {
  const svg = $('wchart'); if (!svg) return;
  const st = ST(), W = svg.clientWidth || 600, Hh = 240, P = { l: 44, r: 16, t: 14, b: 26 };
  svg.setAttribute('viewBox', `0 0 ${W} ${Hh}`);
  let ws = sortedWeights();
  if (wRange) { const from = ymd(addDays(new Date(), -wRange)); ws = ws.filter((w) => w.date >= from); }
  if (ws.length < 2) { svg.innerHTML = `<text x="${W / 2}" y="${Hh / 2}" text-anchor="middle">${ws.length ? 'Log one more weight to see your line.' : 'Log your weight to start the chart.'}</text>`; return; }
  const vals = ws.map((w) => wDisp(w.kg)), goal = st.weightGoal ? wDisp(st.weightGoal) : null;
  let mn = Math.min(...vals, goal ?? Infinity), mx = Math.max(...vals, goal ?? -Infinity); const pad2 = (mx - mn) * 0.15 || 1; mn -= pad2; mx += pad2;
  const t0 = parseYmd(ws[0].date).getTime(), t1 = parseYmd(ws[ws.length - 1].date).getTime() || t0 + 1;
  const x = (d) => P.l + (parseYmd(d).getTime() - t0) / Math.max(1, t1 - t0) * (W - P.l - P.r), y = (v) => P.t + (mx - v) / (mx - mn) * (Hh - P.t - P.b);
  const pts = ws.map((w, i) => [x(w.date), y(vals[i])]);
  let s = `<defs><linearGradient id="wa" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs><g class="grid">`;
  for (let i = 0; i <= 3; i++) { const v = mn + (mx - mn) * i / 3, yy = y(v); s += `<line x1="${P.l}" x2="${W - P.r}" y1="${yy}" y2="${yy}"/><text x="${P.l - 8}" y="${yy + 4}" text-anchor="end">${v.toFixed(1)}</text>`; }
  s += '</g>';
  s += `<path d="M${pts.map((p) => p.map((n) => n.toFixed(1)).join(' ')).join('L')}L${pts[pts.length - 1][0].toFixed(1)} ${Hh - P.b}L${pts[0][0].toFixed(1)} ${Hh - P.b}Z" fill="url(#wa)"/>`;
  s += `<polyline class="line" points="${pts.map((p) => p.map((n) => n.toFixed(1)).join(',')).join(' ')}"/>`;
  if (goal != null) s += `<line class="goal" x1="${P.l}" x2="${W - P.r}" y1="${y(goal)}" y2="${y(goal)}"/><text x="${W - P.r}" y="${y(goal) - 6}" text-anchor="end">Goal ${goal.toFixed(1)}</text>`;
  if (pts.length <= 60) s += pts.slice(0, -1).map((p) => `<circle class="pt" cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="3"/>`).join('');
  const lp = pts[pts.length - 1];
  s += `<circle class="last" cx="${lp[0].toFixed(1)}" cy="${lp[1].toFixed(1)}" r="6"/>`;
  s += `<text x="${P.l}" y="${Hh - 6}">${fmtDate(ws[0].date)}</text><text x="${W - P.r}" y="${Hh - 6}" text-anchor="end">${fmtDate(ws[ws.length - 1].date)}</text>`;
  svg.innerHTML = s;
}
function afterBody() { if (wro) wro.disconnect(); const svg = $('wchart'); if (svg) { wro = new ResizeObserver(drawWeight); wro.observe(svg); } }
function logWeight(date, v) {
  const kg = wStore(v);
  if (!(kg > 20 && kg < 400)) { toast('That weight looks off. Check the number and units.'); return; }
  act((s) => { const e = s.weights.find((w) => w.date === date); if (e) e.kg = Math.round(kg * 100) / 100; else s.weights.push({ id: uid(), date, kg: Math.round(kg * 100) / 100 }); }, []);
  toast(`Logged ${v} ${ST().units}`);
}

/* ================= MONEY ================= */
let mOff = 0;
function viewMoney() {
  const s = S(), st = ST(), d = new Date(); d.setDate(1); d.setMonth(d.getMonth() + mOff);
  const m = `${d.getFullYear()}-${pad(d.getMonth() + 1)}`;
  const items = s.spend.filter((x) => x.date.startsWith(m)).sort((a, b) => b.date.localeCompare(a.date));
  const total = items.reduce((a, x) => a + x.amt, 0);
  const byCat = st.cats.map((c) => [c, items.filter((x) => x.cat === c).reduce((a, x) => a + x.amt, 0)]).filter((x) => x[1] > 0).sort((a, b) => b[1] - a[1]);
  const top = byCat.length ? byCat[0][1] : 1;
  const daysIn = new Date(d.getFullYear(), d.getMonth() + 1, 0).getDate();
  return `<div class="cols"><div class="stack"><article class="card"><div class="wkhead" style="margin-bottom:6px"><button class="round" data-a="mOff" data-id="-1" aria-label="Previous month">‹</button><h2>${MON[d.getMonth()]} ${d.getFullYear()}</h2><button class="round" data-a="mOff" data-id="1" aria-label="Next month">›</button></div>
    <p class="big">${money(total)}<small>spent</small></p>
    ${st.budget ? `<div class="bar${total > st.budget ? ' over' : ''}"><i style="width:${Math.min(total / st.budget * 100, 100)}%"></i></div><p class="sub">${total > st.budget ? `${money(total - st.budget)} over` : `${money(st.budget - total)} left`} of ${money(st.budget)}${mOff === 0 && total <= st.budget ? ` · about ${money((st.budget - total) / Math.max(1, daysIn - new Date().getDate() + 1))} a day for the rest of the month` : ''}</p>` : ''}
    <div class="btns"><button class="pill" data-a="budget">${st.budget ? 'Change budget' : 'Set a monthly budget'}</button></div></article>
   <article class="card"><div class="ch">By category</div>${byCat.map(([c, v]) => `<div class="hbar"><span>${esc(c)}</span><div class="bar"><i style="width:${(v / top * 100).toFixed(0)}%"></i></div><span>${money(v)}</span></div>`).join('') || '<p class="empty">Nothing spent this month.</p>'}</article></div>
  <article class="card"><div class="ch">Spending</div>
   <form class="add" data-f="addSpend" style="margin-top:0"><input name="a" type="number" step="0.01" min="0" inputmode="decimal" placeholder="Amount" aria-label="Amount" required><select name="c" aria-label="Category">${st.cats.map((c) => `<option>${esc(c)}</option>`).join('')}</select><input name="n" placeholder="What for" aria-label="Note" autocomplete="off"><input name="d" type="date" value="${today()}" aria-label="Date"><button class="pill solid">Add</button></form>
   <div class="list" style="margin-top:10px">${items.map((x) => `<div class="row"><div class="grow">${money(x.amt)} · ${esc(x.cat)}<small>${fmtDate(x.date)}${x.note ? ' · ' + esc(x.note) : ''}</small></div>${editBtn('editSpend', x.id, 'entry')}</div>`).join('') || '<p class="empty">No spending logged this month.</p>'}</div></article></div>`;
}
function spendEditor(id) {
  const x = S().spend.find((y) => y.id === id);
  openEditor({
    title: 'Edit spending',
    fields: [{ k: 'amt', label: 'Amount', type: 'number', step: '0.01', value: x.amt, req: true }, { k: 'cat', label: 'Category', type: 'select', options: ST().cats, value: x.cat }, { k: 'note', label: 'What for', value: x.note || '' }, { k: 'date', label: 'Date', type: 'date', value: x.date }],
    save: (f) => act((s) => Object.assign(s.spend.find((y) => y.id === id), { ...f, amt: Math.abs(f.amt || 0) })),
    del: () => act((s) => { s.spend = s.spend.filter((y) => y.id !== id); }),
  });
}

/* ================= GOALS ================= */
const WC = 150, R0 = 34, R1 = 140;
const GOAL_SUGG = [['Pass end-of-year exams', 'Medicine'], ['40 questions a day', 'Medicine'], ['Get every skill signed off', 'Medicine'], ['Present a case on ward round', 'Medicine'],
  ['In bed by 11', 'Sleep'], ['2 litres of water a day', 'Food & water'], ['Gym 3 times a week', 'Health'], ['Call home every Sunday', 'People I love'], ['One full day off each week', 'Calm mind'], ['Save a little every month', 'Money']];
function sector(r0, r1, a0, a1) { const p = (r, a) => `${(WC + r * Math.cos(a)).toFixed(1)} ${(WC + r * Math.sin(a)).toFixed(1)}`; return `M${p(r1, a0)}A${r1} ${r1} 0 0 1 ${p(r1, a1)}L${p(r0, a1)}A${r0} ${r0} 0 0 0 ${p(r0, a0)}Z`; }
function wheelSvg(W) {
  const n = AREAS.length, step = 2 * Math.PI / n;
  let s = '<defs><radialGradient id="wg0" cx="150" cy="150" r="140" gradientUnits="userSpaceOnUse"><stop offset=".2" stop-color="#ffb8e0"/><stop offset="1" stop-color="#fff"/></radialGradient><radialGradient id="wg1" cx="150" cy="150" r="140" gradientUnits="userSpaceOnUse"><stop offset=".2" stop-color="#ff8fcf"/><stop offset="1" stop-color="#ffe4f4"/></radialGradient></defs>';
  [R0 + (R1 - R0) / 2, R1].forEach((r) => { s += `<circle class="guide" cx="${WC}" cy="${WC}" r="${r}"/>`; });
  AREAS.forEach((a, i) => {
    const a0 = -Math.PI / 2 + i * step + 0.025, a1 = a0 + step - 0.05, sc = W[a] || 0;
    s += `<path class="ghost" d="${sector(R0, R1, a0, a1)}"/>`;
    if (sc) s += `<path class="fill f${i % 2}" d="${sector(R0, R0 + (R1 - R0) * sc / 10, a0, a1)}"/>`;
    const am = (a0 + a1) / 2, c = Math.cos(am), lx = WC + (R1 + 16) * c, ly = WC + (R1 + 16) * Math.sin(am) + (Math.sin(am) > 0.3 ? 10 : Math.sin(am) < -0.3 ? -14 : 0);
    const anc = c > 0.25 ? 'start' : c < -0.25 ? 'end' : 'middle';
    s += `<text x="${lx.toFixed(1)}" y="${ly.toFixed(1)}" text-anchor="${anc}" class="wl">${esc(a)}</text><text x="${lx.toFixed(1)}" y="${(ly + 17).toFixed(1)}" text-anchor="${anc}" class="wv">${sc ? sc + ' of 10' : 'tap to score'}</text>`;
  });
  const vals = AREAS.map((a) => W[a]).filter(Boolean);
  s += `<text class="avg" x="${WC}" y="${WC + 9}">${vals.length ? (vals.reduce((a, b) => a + b, 0) / vals.length).toFixed(1) : '–'}</text>`;
  return s;
}
function viewGoals() {
  const s = S(), have = new Set(s.goals.map((g) => g.title.toLowerCase())), full = s.goals.length >= 10;
  return `<div class="cols"><article class="card"><div class="ch">Life wheel</div><p class="sub">Tap or drag on a slice to score that part of life from 1 to 10.</p>
   <svg id="wheel" viewBox="-95 -40 490 380" role="img" aria-label="Life wheel">${wheelSvg(s.wheel)}</svg></article>
  <article class="card"><div class="ch">Top 10 for the year<span class="end sub">${s.goals.filter((g) => g.done).length} of ${s.goals.length} done</span></div>
   <ol class="goals">${s.goals.map((g) => `<li>${btnCheck('goal', g.id, g.done, g.title, esc(g.area || ''))}${editBtn('editGoal', g.id, g.title)}</li>`).join('')}</ol>
   ${s.goals.length ? '' : '<p class="empty">What would make this year a great one?</p>'}
   ${full ? '<p class="sub warn" style="margin-top:8px">Your top 10 is full. Remove one to add another.</p>' : `<form class="add" data-f="addGoal"><input name="t" placeholder="Add a goal" aria-label="Goal" autocomplete="off"><select name="a" aria-label="Area">${AREAS.map((a) => `<option>${esc(a)}</option>`).join('')}</select><button class="pill">Add</button></form>
   <div class="pills" style="margin-top:10px">${GOAL_SUGG.filter(([t]) => !have.has(t.toLowerCase())).map(([t, a]) => `<button class="pill ghost small" data-a="suggGoal" data-id="${esc(t)}|${esc(a)}">+ ${esc(t)}</button>`).join('')}</div>`}</article></div>`;
}
function afterGoals() {
  const w = $('wheel'); if (!w) return;
  let drag = false, tmp = null;
  const hit = (e) => {
    const p = new DOMPoint(e.clientX, e.clientY).matrixTransform(w.getScreenCTM().inverse());
    const dx = p.x - WC, dy = p.y - WC, d = Math.hypot(dx, dy); if (d > R1 + 30) return null;
    const ang = (Math.atan2(dy, dx) + Math.PI / 2 + 4 * Math.PI) % (2 * Math.PI);
    return { area: AREAS[Math.floor(ang / (2 * Math.PI / AREAS.length)) % AREAS.length], sc: clamp(Math.round((d - R0) / (R1 - R0) * 10), 1, 10) };
  };
  w.addEventListener('pointerdown', (e) => { const h = hit(e); if (!h) return; drag = h.area; w.setPointerCapture(e.pointerId); tmp = { ...S().wheel, [h.area]: h.sc }; w.innerHTML = wheelSvg(tmp); });
  w.addEventListener('pointermove', (e) => { if (!drag) return; const h = hit(e); if (!h) return; tmp = { ...S().wheel, [drag]: h.sc }; w.innerHTML = wheelSvg(tmp); });
  const end = () => { if (!drag) return; drag = false; const t = tmp; act((s) => { s.wheel = t; }, []); };
  w.addEventListener('pointerup', end); w.addEventListener('pointercancel', end);
}
function goalEditor(id) {
  const g = S().goals.find((x) => x.id === id);
  openEditor({
    title: 'Edit goal',
    fields: [{ k: 'title', label: 'Goal', value: g.title, req: true }, { k: 'area', label: 'Part of life', type: 'select', options: AREAS, value: g.area }, { k: 'why', label: 'Why it matters', type: 'textarea', value: g.why || '', rows: 2 }, { k: 'done', label: 'Done', type: 'check', value: g.done }],
    save: (f) => act((s) => Object.assign(s.goals.find((x) => x.id === id), f), []),
    del: () => act((s) => { s.goals = s.goals.filter((x) => x.id !== id); }, []),
  });
}

/* ================= JOURNAL ================= */
let jq = '';
function viewJournal() {
  const s = S(), q = jq.toLowerCase();
  const notes = s.notes.filter((n) => !q || n.text.toLowerCase().includes(q)).sort((a, b) => (b.pinned ? 1 : 0) - (a.pinned ? 1 : 0) || b.at - a.at);
  const refl = Object.entries(s.days).filter(([, d]) => (d.journal || d.mood) && (!q || (d.journal || '').toLowerCase().includes(q))).sort((a, b) => b[0].localeCompare(a[0])).slice(0, 60);
  return `<article class="card" style="margin-bottom:16px"><form data-f="addNote" style="display:grid;gap:10px"><label class="ch" for="noteText" style="margin:0">New note</label><textarea id="noteText" name="t" rows="3" placeholder="Something to remember: a drug dose, a tip from the registrar, a thought…"></textarea><div class="btns" style="margin:0"><button class="pill solid">Save note</button></div></form></article>
  <input id="jq" type="search" placeholder="Search notes and reflections" aria-label="Search" value="${esc(jq)}" style="margin-bottom:4px">
  <div class="notes">${notes.map((n) => { const d = new Date(n.at); return `<div class="notecard${n.pinned ? ' pinned' : ''}"><div class="meta"><span>${d.getDate()} ${MON[d.getMonth()]} ${d.getFullYear()}</span><button class="iconbtn" data-a="pin" data-id="${esc(n.id)}" aria-label="${n.pinned ? 'Unpin' : 'Pin'}">${n.pinned ? '★' : '☆'}</button>${editBtn('editNote', n.id, 'note')}</div><p>${esc(n.text)}</p></div>`; }).join('') || '<p class="empty">No notes yet.</p>'}</div>
  <h2 style="margin:24px 0 10px">Daily reflections</h2>
  <div class="notes">${refl.map(([date, d]) => `<div class="notecard"><div class="meta"><span>${fmtDate(date, true)} ${parseYmd(date).getFullYear()}</span>${d.mood ? `<span style="flex:0">${face(d.mood).replace('<svg ', '<svg width="28" height="28" ')}</span>` : ''}</div><p>${esc(d.journal || MOODS[d.mood - 1])}</p></div>`).join('') || '<p class="empty">Reflections you write on the Today page show up here.</p>'}</div>`;
}
function afterJournal() { const i = $('jq'); if (i) i.addEventListener('input', () => { jq = i.value; const pos = i.selectionStart; render(); const j = $('jq'); j.focus(); j.setSelectionRange(pos, pos); }); }

/* ================= INSIGHTS ================= */
function viewInsights() {
  const s = S(), st = ST(), t = today();
  const start = addDays(monday(new Date()), -52 * 7);
  let px = '';
  for (let i = 0; i < 53 * 7; i++) {
    const d = ymd(addDays(start, i)); if (d > t) { px += '<i style="opacity:0"></i>'; continue; }
    const sc = d === t ? score(t) : s.scores[d] ?? (s.days[d] ? score(d) : null);
    px += `<i class="${sc >= st.medalAt ? 'won' : ''}" style="${sc != null ? `background:rgba(255,${Math.round(255 - sc * 0.9)},${Math.round(230 - sc * 0.5)},${(0.15 + sc / 100 * 0.85).toFixed(2)})` : ''}" title="${fmtDate(d)}${sc != null ? ': ' + sc + '%' : ''}"></i>`;
  }
  const range = (a, b) => [...Array(b - a)].map((_, i) => dayOf(s, ymd(addDays(new Date(), -(a + i)))));
  const avg = (arr, f) => { const v = arr.map(f).filter((x) => x != null); return v.length ? v.reduce((x, y) => x + y, 0) / v.length : null; };
  const cur = range(0, 7), prev = range(7, 14);
  const rows = [['Sleep', (d) => d.sleep, (v) => fmtH(v) + ' h'], ['Water', (d) => d.water, (v) => v.toFixed(1) + ' glasses'], ['Questions', (d) => d.q, (v) => Math.round(v) + ' a day'],
    ['Study', (d) => d.focus, (v) => Math.round(v) + ' min a day'], ['Steps', (d) => d.steps, (v) => Math.round(v).toLocaleString('en')], ['Mood', (d) => d.mood, (v) => v.toFixed(1) + ' of 5']];
  const medals = Object.entries(s.scores).filter(([, v]) => v >= st.medalAt).length;
  let mStreak = 0; for (let i = 0; i < 400; i++) { const d = ymd(addDays(new Date(), -i)); const sc = i ? s.scores[d] : score(t); if (sc >= st.medalAt) mStreak++; else if (i) break; }
  const moods = [1, 2, 3, 4, 5].map((m) => range(0, 30).filter((d) => d.mood === m).length), mMax = Math.max(1, ...moods);
  return `<div class="kpis" style="margin-bottom:16px"><div class="kpi"><b>${medals}</b><span>medals earned</span></div><div class="kpi"><b>${mStreak}</b><span>medal days in a row</span></div><div class="kpi"><b>${Object.keys(s.days).length}</b><span>days tracked</span></div><div class="kpi"><b>${s.cases.length}</b><span>cases logged</span></div></div>
  <article class="card" style="margin-bottom:16px"><div class="ch">Your year in pixels<span class="end sub">Brighter means more of the plan done</span></div><div class="scroll"><div class="pixels">${px}</div></div></article>
  <div class="cols"><article class="card"><div class="ch">This week vs last week</div>
   ${rows.map(([l, f, fm]) => { const a = avg(cur, f), b = avg(prev, f); const up = a != null && b != null ? a - b : null; return `<div class="row"><div class="grow">${l}<small>${b == null ? 'no data last week' : 'last week ' + fm(b)}</small></div><b style="font-weight:500">${a == null ? '–' : fm(a)}</b>${up != null && Math.abs(up) > 0.01 ? `<span class="sub">${up > 0 ? '↑' : '↓'}</span>` : ''}</div>`; }).join('')}</article>
   <article class="card"><div class="ch">Mood, last 30 days</div>${[5, 4, 3, 2, 1].map((m) => `<div class="hbar"><span style="display:flex;align-items:center;gap:6px">${face(m).replace('<svg ', '<svg width="24" height="24" ')}${MOODS[m - 1]}</span><div class="bar"><i style="width:${(moods[m - 1] / mMax * 100).toFixed(0)}%"></i></div><span>${moods[m - 1]}</span></div>`).join('')}</article></div>`;
}

/* ================= ME & SETTINGS ================= */
let authMode = null;
function viewMe() {
  const st = ST(), u = store.user;
  const acct = !store.available ? `<p class="sub">Accounts work on the live website. Here, everything is saved on this device.</p>`
    : u ? `<p>Signed in as <b>${esc(u.name || u.email)}</b></p><p class="sub">${esc(u.email)} · your planner syncs to every device you sign in on.</p>
      <div class="btns"><button class="pill" data-a="acctName">Change name</button><button class="pill" data-a="acctPw">Change password</button><button class="pill" data-a="signOut">Sign out</button><button class="pill danger" data-a="acctDel">Delete account</button></div>`
    : `<p class="sub" style="margin-bottom:10px">${store.setup ? 'Create your account so your planner is saved safely and syncs between your phone and laptop. This planner is just for you, so once your account exists, nobody else can sign up.' : 'Sign in to sync your planner across your devices.'}</p>
      <form data-f="auth" class="form" autocomplete="on">${store.setup ? '<label>Your name<input name="name" value="Ifru" autocomplete="given-name"></label>' : ''}<label>Email<input name="email" type="email" required autocomplete="email"></label><label>Password<input name="password" type="password" required minlength="${store.setup ? 8 : 1}" autocomplete="${store.setup ? 'new-password' : 'current-password'}"></label>
      <div style="align-self:end"><button class="pill solid">${store.setup ? 'Create my account' : 'Sign in'}</button></div></form><p class="sub warn" id="authErr" aria-live="polite"></p>`;
  const num2 = (k, label, extra = '') => `<label>${label}<input type="number" data-set="${k}" value="${st[k] ?? ''}" ${extra}></label>`;
  return `<div class="cols"><div class="stack">
   <article class="card"><div class="ch">${icon('me', 20)} Account</div>${acct}<p class="sub" style="margin-top:10px">${esc(store.status)}</p></article>
   <article class="card"><div class="ch">About you</div><div class="form">
    <label>Name<input data-set="name" value="${esc(st.name)}"></label>
    <label>Graduation date<input type="date" data-set="gradDate" value="${esc(st.gradDate || '')}"></label>
    ${num2('height', 'Height (cm)', 'min="100" max="230"')}
    <label>Weight units<select data-set="units"><option${st.units === 'kg' ? ' selected' : ''}>kg</option><option${st.units === 'lb' ? ' selected' : ''}>lb</option></select></label>
    <label>Currency symbol<input data-set="currency" value="${esc(st.currency)}" maxlength="4"></label>
    <label>Question bank name<input data-set="qbank" value="${esc(st.qbank)}"></label></div></article>
   <article class="card"><div class="ch">Daily targets</div><div class="form">
    ${num2('sleepMin', 'Sleep from (h)', 'min="3" max="12" step="0.5"')}${num2('sleepMax', 'Sleep to (h)', 'min="3" max="12" step="0.5"')}
    <label>Usual wake-up<input type="time" data-set="wake" value="${esc(st.wake)}"></label>
    ${num2('waterGoal', 'Glasses of water', 'min="1" max="30"')}${num2('glassMl', 'Glass size (ml)', 'min="50" max="1000" step="50"')}
    ${num2('qGoal', 'Questions a day', 'min="0" max="500"')}${num2('ankiGoal', 'Anki reviews a day', 'min="0" max="2000"')}${num2('studyGoal', 'Study minutes a day', 'min="0" max="900" step="15"')}
    ${num2('focusLen', 'Focus block (min)', 'min="5" max="120" step="5"')}${num2('stepGoal', 'Steps a day', 'min="0" max="50000" step="500"')}${num2('readGoal', 'Pages a day', 'min="0" max="500"')}
    ${num2('medalAt', 'Medal at (%)', 'min="10" max="100" step="5"')}${num2('budget', 'Monthly budget', 'min="0" step="10"')}
    <label class="wide2">Spending categories (comma separated)<input data-set="cats" value="${esc(st.cats.join(', '))}"></label></div></article></div>
  <div class="stack"><article class="card"><div class="ch">Today page</div><p class="sub">Show, hide and reorder the cards on Today.</p>${cardList()}</article>
   <article class="card"><div class="ch">Your data</div><p class="sub">Download a copy of everything, or restore from a copy.</p>
    <div class="btns"><button class="pill" data-a="export">Download a backup</button><label class="pill" for="importFile" style="cursor:pointer">Restore from a backup</label><input type="file" id="importFile" accept="application/json,.json" hidden></div>
    <div class="btns"><button class="pill" data-a="tour">Run the welcome setup again</button><button class="pill danger" data-a="wipe">Start fresh</button></div></article></div></div>`;
}
function cardList() {
  const cs = ST().cards;
  return cs.map((c, i) => `<div class="cardrow"><label><input type="checkbox" data-a="cardOn" data-id="${c.id}"${c.on ? ' checked' : ''}>${esc((CARDS.find((x) => x[0] === c.id) || [, c.id])[1])}</label><button class="iconbtn" data-a="cardMove" data-id="${c.id}|-1" aria-label="Move up"${i ? '' : ' disabled'}>↑</button><button class="iconbtn" data-a="cardMove" data-id="${c.id}|1" aria-label="Move down"${i < cs.length - 1 ? '' : ' disabled'}>↓</button></div>`).join('');
}
function afterMe() {
  const f = $('importFile');
  if (f) f.addEventListener('change', async () => {
    const file = f.files[0]; if (!file) return;
    let data; try { data = JSON.parse(await file.text()); } catch { toast('That file isn\'t a planner backup.'); return; }
    if (!data || typeof data !== 'object' || !data.settings) { toast('That file isn\'t a planner backup.'); return; }
    confirmBox('Restore this backup?', 'It replaces everything in your planner now. You can undo straight after.', 'Restore', () => { undoStack.push(JSON.stringify(S())); replaceAll(data); toast('Backup restored'); });
  });
}
const SET_NUM = ['height', 'sleepMin', 'sleepMax', 'waterGoal', 'glassMl', 'qGoal', 'ankiGoal', 'studyGoal', 'focusLen', 'stepGoal', 'readGoal', 'medalAt', 'budget'];
document.addEventListener('change', (e) => {
  const el = e.target.closest('[data-set]'); if (!el) return;
  const k = el.dataset.set; let v = el.value;
  if (SET_NUM.includes(k)) { v = num(v); if (v == null && k !== 'height') { toast('Enter a number.'); return; } if (v != null) v = clamp(v, el.min ? +el.min : -Infinity, el.max ? +el.max : Infinity); }
  if (k === 'cats') { v = v.split(',').map((x) => x.trim()).filter(Boolean).slice(0, 20); if (!v.length) return; }
  if (k === 'name') v = v.trim().slice(0, 40) || 'Ifru';
  if (k === 'gradDate') v = v || null;
  if (k === 'sleepMax' && v < ST().sleepMin) { toast('Make it at least your minimum.'); return; }
  act((s) => { s.settings[k] = v; if (k === 'focusLen' && !timer.running) setTimerMode(timer.mode); }, []);
});

/* ================= click and form handlers ================= */
const SUPP_SUGG = [['Vitamin D', '09:00'], ['Iron', '09:00'], ['Omega-3', '13:00'], ['B12', '09:00'], ['Magnesium', '21:30']];
const H = {
  tour: () => openTour(),
  scoreJump: (id) => {
    const el = $('card-' + (id === 'study' && !cardOn('study') ? 'focus' : id)); if (!el) return;
    el.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'center' });
    el.classList.remove('flash'); void el.offsetWidth; el.classList.add('flash');
  },
  more: () => openEditor({ title: 'All pages', extra: `<div class="list">${VIEWS.map(([id, l]) => `<a class="navlink" href="#${id}" onclick="document.getElementById('dlg').close()"${id === view ? ' aria-current="page"' : ''}>${icon(id)}${l}</a>`).join('')}</div>` }),
  customize: () => openEditor({ title: 'Today page cards', extra: `<div id="cardListDlg">${cardList()}</div>` }),
  cardOn: (id, el) => act((s) => { s.settings.cards.find((c) => c.id === id).on = el.checked; }),
  cardMove: (v) => { const [id, d] = v.split('|'); act((s) => { const cs = s.settings.cards, i = cs.findIndex((c) => c.id === id), j = i + +d; if (j < 0 || j >= cs.length) return; [cs[i], cs[j]] = [cs[j], cs[i]]; }); const l = $('cardListDlg'); if (l) l.innerHTML = cardList(); },
  water: (n) => act((s) => { const d = mutDay(s); d.water = clamp(d.water + +n, 0, 40); }),
  clearSleep: () => act((s) => { mutDay(s).sleep = null; }),
  steps: (n) => act((s) => { const d = mutDay(s); d.steps = clamp(d.steps + +n, 0, 200000); }),
  read: (n) => act((s) => { const d = mutDay(s); d.reading = clamp(d.reading + +n, 0, 5000); }),
  qPlus: (n) => act((s) => { mutDay(s).q += +n; }),
  ankiPlus: (n) => act((s) => { mutDay(s).anki += +n; }),
  studyPlus: (n) => act((s) => { mutDay(s).focus += +n; }),
  logStudy: studyEditor,
  setNum: (k) => {
    const labels = { water: 'Glasses of water today', steps: 'Steps today', reading: 'Pages read today' };
    openEditor({ title: labels[k], fields: [{ k: 'v', label: 'Total', type: 'number', min: 0, value: dayOf(S())[k] }], save: (f) => act((s) => { mutDay(s)[k] = Math.max(0, Math.round(f.v || 0)); }) });
  },
  habit: (id) => act((s) => { const d = mutDay(s); d.habits[id] = !d.habits[id]; }),
  habitDay: (v) => { const [id, date] = v.split('|'); act((s) => { const d = mutDay(s, date); d.habits[id] = !d.habits[id]; }, [date]); },
  habitMove: (v) => { const [id, d] = v.split('|'); act((s) => { const hs = s.habits, i = hs.findIndex((h) => h.id === id); let j = i + +d; while (hs[j] && hs[j].archived) j += +d; if (j < 0 || j >= hs.length) return; [hs[i], hs[j]] = [hs[j], hs[i]]; }, []); },
  editHabit: habitEditor,
  take: (id) => act((s) => { const d = mutDay(s); d.taken[id] = !d.taken[id]; }),
  suggSupp: (v) => { const [n, t] = v.split('|'); act((s) => s.supps.push({ id: uid(), name: n, time: t, c: s.supps.length % CAPS.length })); },
  editSupp: (id) => { const x = S().supps.find((y) => y.id === id); openEditor({ title: 'Edit supplement', fields: [{ k: 'name', label: 'Name', value: x.name, req: true }, { k: 'time', label: 'Time', type: 'time', value: x.time }, { k: 'dose', label: 'Dose', value: x.dose || '', ph: '1000 IU' }], save: (f) => act((s) => Object.assign(s.supps.find((y) => y.id === id), f)), del: () => act((s) => { s.supps = s.supps.filter((y) => y.id !== id); }) }); },
  mood: (n) => act((s) => { const d = mutDay(s); d.mood = d.mood === +n ? null : +n; }),
  called: (id) => act((s) => { s.people.find((p) => p.id === id).last = today(); }, []),
  editPerson: (id) => { const p = S().people.find((x) => x.id === id); openEditor({ title: 'Edit person', fields: [{ k: 'name', label: 'Name', value: p.name, req: true }, { k: 'every', label: 'Check in every (days)', type: 'number', min: 0, value: p.every || '' }, { k: 'last', label: 'Last talked', type: 'date', value: p.last || '' }, { k: 'notes', label: 'Notes', type: 'textarea', value: p.notes || '', rows: 2, ph: 'Birthday, what they\'re up to…' }], save: (f) => act((s) => Object.assign(s.people.find((x) => x.id === id), { ...f, every: f.every ? Math.round(f.every) : null, last: f.last || null }), []), del: () => act((s) => { s.people = s.people.filter((x) => x.id !== id); }, []) }); },
  timerGo: () => { if (timer.running) { timer.running = false; timer.left = Math.max(0, (timer.endAt - Date.now()) / 1000); document.title = 'Ifru\'s planner'; } else { timer.endAt = Date.now() + timer.left * 1000; timer.running = true; } render(); },
  timerReset: () => { setTimerMode(timer.mode); document.title = 'Ifru\'s planner'; render(); },
  timerMode: (m) => { setTimerMode(m); render(); },
  newEvent: () => eventEditor(null),
  editEvent: (id, el) => eventEditor(id, {}, el.dataset.date || today()),
  qa: (q) => addEventFrom(q),
  wk: (n) => { wk = +n === 0 ? 0 : wk + +n; render(); },
  newExam: () => examEditor(null),
  editExam: examEditor,
  revised: (id) => act((s) => { s.topics.find((x) => x.id === id).last = today(); }, []),
  conf: (v) => { const [id, c] = v.split('|'); act((s) => { const x = s.topics.find((y) => y.id === id); x.conf = x.conf === +c ? 0 : +c; x.last = today(); }, []); },
  topicSort: (k) => { topicSort = k; render(); },
  editTopic: (id) => { const x = S().topics.find((y) => y.id === id); openEditor({ title: 'Edit topic', fields: [{ k: 'name', label: 'Topic', value: x.name, req: true }, { k: 'conf', label: 'Confidence', type: 'select', options: [[0, 'Not started'], [1, '1 · Not confident'], [2, '2 · Getting there'], [3, '3 · Confident']], value: x.conf }, { k: 'last', label: 'Last revised', type: 'date', value: x.last || '' }, { k: 'notes', label: 'Notes', type: 'textarea', value: x.notes || '', rows: 3 }], save: (f) => act((s) => Object.assign(s.topics.find((y) => y.id === id), { ...f, conf: +f.conf, last: f.last || null }), []), del: () => act((s) => { s.topics = s.topics.filter((y) => y.id !== id); }, []) }); },
  newRot: (n) => rotEditor(null, n),
  editRot: (id) => rotEditor(id),
  newCase: () => caseEditor(null),
  editCase: caseEditor,
  skillPlus: (id) => act((s) => { s.skills.find((k) => k.id === id).log.push(today()); }, []),
  skillSign: (id) => act((s) => { const k = s.skills.find((x) => x.id === id); k.signed = !k.signed; }, []),
  editSkill: skillEditor,
  task: (id) => act((s) => { const x = s.tasks.find((y) => y.id === id); x.done = x.done ? false : today(); }, []),
  editTask: taskEditor,
  taskFilter: (k) => { taskFilter = k; render(); },
  clearDone: () => confirmBox('Clear done tasks?', 'They\'re removed for good, but you can undo straight after.', 'Clear', () => act((s) => { s.tasks = s.tasks.filter((x) => !x.done); }, [])),
  wRange: (n) => { wRange = +n; render(); },
  weightGoal: () => openEditor({ title: 'Weight goal', fields: [{ k: 'g', label: `Goal (${ST().units})`, type: 'number', step: '0.1', value: ST().weightGoal ? wDisp(ST().weightGoal).toFixed(1) : '' }, { k: 'note', type: 'note', text: 'Leave it empty to have no goal.' }], save: (f) => act((s) => { s.settings.weightGoal = f.g ? wStore(f.g) : null; }, []) }),
  editWeight: (id) => { const w = S().weights.find((x) => x.id === id); openEditor({ title: 'Edit weight', fields: [{ k: 'v', label: `Weight (${ST().units})`, type: 'number', step: '0.1', value: wDisp(w.kg).toFixed(1), req: true }, { k: 'date', label: 'Date', type: 'date', value: w.date }, { k: 'note', label: 'Note', value: w.note || '' }], save: (f) => act((s) => Object.assign(s.weights.find((x) => x.id === id), { kg: Math.round(wStore(f.v) * 100) / 100, date: f.date || w.date, note: f.note }), []), del: () => act((s) => { s.weights = s.weights.filter((x) => x.id !== id); }, []) }); },
  delWorkout: (id) => act((s) => { s.workouts = s.workouts.filter((x) => x.id !== id); }, []),
  mOff: (n) => { mOff += +n; render(); },
  budget: () => openEditor({ title: 'Monthly budget', fields: [{ k: 'b', label: `Budget (${ST().currency})`, type: 'number', min: 0, value: ST().budget || '' }], save: (f) => act((s) => { s.settings.budget = Math.max(0, f.b || 0); }, []) }),
  editSpend: spendEditor,
  goal: (id) => act((s) => { const g = s.goals.find((x) => x.id === id); g.done = !g.done; }, []),
  editGoal: goalEditor,
  suggGoal: (v) => { const [t, a] = v.split('|'); if (S().goals.length >= 10) return; act((s) => s.goals.push({ id: uid(), title: t, area: a, done: false }), []); },
  pin: (id) => act((s) => { const n = s.notes.find((x) => x.id === id); n.pinned = !n.pinned; }, []),
  editNote: (id) => { const n = S().notes.find((x) => x.id === id); openEditor({ title: 'Edit note', fields: [{ k: 't', label: 'Note', type: 'textarea', value: n.text, rows: 8, req: true }], save: (f) => act((s) => { s.notes.find((x) => x.id === id).text = f.t.slice(0, 10000); }, []), del: () => act((s) => { s.notes = s.notes.filter((x) => x.id !== id); }, []) }); },
  signOut: () => confirmBox('Sign out?', 'Your planner stays safe in your account. This device is cleared.', 'Sign out', async () => { await auth('logout'); toast('Signed out'); }),
  acctName: () => openEditor({ title: 'Your name', fields: [{ k: 'n', label: 'Name', value: store.user.name, req: true }], save: async (f) => { const r = await auth('profile', { name: f.n }); if (r.error) return r; toast('Saved'); } }),
  acctPw: () => openEditor({ title: 'Change password', intro: 'Other devices will be signed out.', fields: [{ k: 'c', label: 'Current password', type: 'password', req: true, ac: 'current-password' }, { k: 'n', label: 'New password (8+ characters)', type: 'password', req: true, ac: 'new-password' }], save: async (f) => { const r = await auth('password', { current: f.c, next: f.n }); if (r.error) return r; toast('Password changed'); } }),
  acctDel: () => openEditor({ title: 'Delete your account?', intro: 'This permanently deletes your account and the planner saved in it. Download a backup first if you want to keep anything.', fields: [{ k: 'p', label: 'Password', type: 'password', req: true, ac: 'current-password' }], saveLabel: 'Delete forever', save: async (f) => { const r = await auth('delete', { password: f.p }); if (r.error) return r; toast('Account deleted'); } }),
  export: () => {
    const blob = new Blob([JSON.stringify(S(), null, 1)], { type: 'application/json' });
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = `ifru-planner-${today()}.json`; document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  },
  wipe: () => confirmBox('Start fresh?', 'This clears everything in your planner, here and in your account. Download a backup first if you might want it.', 'Clear everything', () => { undoStack.push(JSON.stringify(S())); const keep = { name: ST().name }; replaceAll({ settings: keep }); toast('Cleared. Undo is still available.'); }),
};
document.addEventListener('click', (e) => {
  const b = e.target.closest('[data-a]'); if (!b || b.disabled) return;
  const fn = H[b.dataset.a]; if (!fn) return;
  if (b.type !== 'checkbox') e.preventDefault();
  fn(b.dataset.id, b, e);
});

function addEventFrom(text) {
  const r = parseWhen(text);
  const msg = $('qaMsg');
  if (r.err) { if (msg) msg.textContent = r.err; return false; }
  const ev = { id: uid(), title: r.title.slice(0, 80), time: r.time, dur: 60, kind: guessKind(r.title), src: text };
  if (r.days) { ev.days = r.days; ev.from = today(); } else ev.date = r.date || today();
  act((s) => { s.events.push(ev); if (ev.date) wk = Math.round((monday(parseYmd(ev.date)) - monday(new Date())) / (7 * 864e5)); }, []);
  const when = ev.days ? 'every ' + ev.days.map((i) => DAYS[i]).join(', ') : fmtDate(ev.date, true);
  toast(`Added ${ev.title}, ${when} at ${ev.time}${r.guessed ? ' (no time given, so 09:00)' : ''}`);
  return true;
}

function askChoice() {
  openEditor({ title: 'Two planners found', intro: 'This device has planner data from before you signed in, and your account has a planner too.', saveLabel: 'Combine both', save: () => { resolveLogin('merge'); toast('Combined and synced'); }, extra: '<button type="button" class="pill" id="useAcct">Use my account\'s planner only</button>' });
  $('useAcct').onclick = () => { resolveLogin('account'); $('dlg').close(); toast('Signed in'); };
  $('edCancel').hidden = true;
}
initOnboard({ toast: (m) => toast(m), onChoice: askChoice });
const F = {
  quickTask: (f, d) => { const t = String(d.get('t')).trim(); if (t) addTaskFrom(t, false); },
  addTask: (f, d) => { const t = String(d.get('t')).trim(); if (t) addTaskFrom(t, d.get('p')); },
  quickWeight: (f, d) => { const v = num(d.get('w')); if (v) logWeight(today(), v); },
  addWeight: (f, d) => { const v = num(d.get('w')); if (v) logWeight(String(d.get('d')) || today(), v); },
  addSupp: (f, d) => { const n = String(d.get('n')).trim(); if (n) act((s) => s.supps.push({ id: uid(), name: n.slice(0, 40), time: String(d.get('t')) || '09:00', c: s.supps.length % CAPS.length })); },
  addPerson: (f, d) => { const n = String(d.get('n')).trim(); if (n) act((s) => s.people.push({ id: uid(), name: n.slice(0, 40), last: null, every: 7 }), []); },
  quickSpend: (f, d) => { const a = num(d.get('a')); if (a > 0) act((s) => s.spend.push({ id: uid(), amt: Math.round(a * 100) / 100, cat: String(d.get('c')), date: today(), note: '' }), []); },
  addSpend: (f, d) => { const a = num(d.get('a')); if (a > 0) act((s) => s.spend.push({ id: uid(), amt: Math.round(a * 100) / 100, cat: String(d.get('c')), note: String(d.get('n')).trim().slice(0, 80), date: String(d.get('d')) || today() }), []); },
  quickEvent: (f, d) => { const t = String(d.get('t')).trim(); if (t) addEventFrom(t); },
  addTopic: (f, d) => { const n = String(d.get('n')).trim(); if (n) act((s) => s.topics.push({ id: uid(), name: n.slice(0, 60), conf: 0, last: null }), []); },
  addSkill: (f, d) => { const n = String(d.get('n')).trim(); if (n) act((s) => s.skills.push({ id: uid(), name: n.slice(0, 60), target: clamp(Math.round(num(d.get('t')) || 0), 0, 99), log: [], signed: false }), []); },
  addHabit: (f, d) => { const n = String(d.get('n')).trim(); if (n) act((s) => s.habits.push({ id: uid(), name: n.slice(0, 80), group: String(d.get('g')).trim().slice(0, 30) || 'Other', days: [0, 1, 2, 3, 4, 5, 6] })); },
  addWorkout: (f, d) => { const m = num(d.get('m')); if (m > 0) act((s) => s.workouts.push({ id: uid(), type: String(d.get('ty')), min: Math.round(m), date: String(d.get('d')) || today() }), []); },
  addGoal: (f, d) => { const t = String(d.get('t')).trim(); if (t && S().goals.length < 10) act((s) => s.goals.push({ id: uid(), title: t.slice(0, 80), area: String(d.get('a')), done: false }), []); },
  addNote: (f, d) => { const t = String(d.get('t')).trim(); if (t) act((s) => s.notes.push({ id: uid(), text: t.slice(0, 10000), at: Date.now(), pinned: false }), []); },
  auth: async (f, d) => {
    const btn = f.querySelector('button'); btn.disabled = true; $('authErr').textContent = '';
    const action = store.setup ? 'signup' : 'login';
    const r = await auth(action, { email: d.get('email'), password: d.get('password'), name: d.get('name') });
    btn.disabled = false;
    if (r.error) { $('authErr').textContent = r.error; return; }
    if (r.choice) { askChoice(); return; }
    toast(action === 'signup' ? 'Welcome, your planner is saved to your account' : 'Signed in');
    location.hash = '#today';
  },
};
document.addEventListener('submit', (e) => {
  const f = e.target.closest('form[data-f]'); if (!f) return;
  e.preventDefault();
  const fn = F[f.dataset.f]; if (!fn) return;
  const d = new FormData(f);
  fn(f, d);
  if (f.dataset.f !== 'auth') f.reset();
});
document.addEventListener('change', (e) => {
  if (e.target.id === 'wake' && e.target.value) act((s) => { s.settings.wake = e.target.value; });
});
let jt = 0;
document.addEventListener('input', (e) => {
  const el = e.target.closest('[data-journal]'); if (!el) return;
  const d = mutDay(S(), el.dataset.journal); d.journal = el.value.slice(0, 5000);
  clearTimeout(jt); jt = setTimeout(commit, 600);
});

/* ================= render & routing ================= */
const RENDER = { today: [viewToday, afterToday], week: [viewWeek, afterWeek], study: [viewStudy], placement: [viewPlacement], tasks: [viewTasks], habits: [viewHabits], body: [viewBody, afterBody], money: [viewMoney], goals: [viewGoals, afterGoals], journal: [viewJournal, afterJournal], insights: [viewInsights], me: [viewMe, afterMe] };
function render() {
  const ae = document.activeElement;
  const keepJournal = ae && ae.dataset && ae.dataset.journal;
  renderChrome();
  const [v, after] = RENDER[view];
  $('view').innerHTML = v();
  if (after) after();
  if (keepJournal) { const j = document.querySelector('[data-journal]'); if (j) { j.focus(); j.setSelectionRange(j.value.length, j.value.length); } }
  syncGate();
}
function route() {
  const h = location.hash.slice(1);
  const next = RENDER[h] ? h : 'today';
  const changed = next !== view; view = next;
  if (changed) scoreSeen = false;
  render();
  if (changed) window.scrollTo(0, 0);
}
store.onChange = () => render();
window.addEventListener('hashchange', route);

let lastDay = today();
setInterval(() => { if (today() !== lastDay) { lastDay = today(); render(); } }, 60000);

loadLocal();
setTimerMode('focus');
route();
boot();
startSyncLoop();
