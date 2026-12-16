// Planner data: shape, defaults, saving on this device, and syncing to Ifru's account.
import { clone, merge3, today, uid } from './util.js';

export const CARDS = [
  ['sleep', 'Sleep'], ['water', 'Food & water'], ['study', 'Study today'], ['focus', 'Focus timer'],
  ['habits', 'Habits'], ['tasks', 'To do'], ['weight', 'Weight'], ['mood', 'Mood & reflection'],
  ['supps', 'Supplements'], ['steps', 'Steps'], ['reading', 'Reading'], ['spend', 'Spending'],
  ['medals', 'Medals this week'], ['people', 'People I love'],
];
const OFF_BY_DEFAULT = ['reading'];

export const AREAS = ['Medicine', 'Health', 'Sleep', 'Food & water', 'Calm mind', 'Money', 'People I love', 'Fun'];
export const EVENT_KINDS = [
  ['placement', 'Placement', '#ffd1e8'], ['teaching', 'Teaching', '#e4d4ff'], ['oncall', 'On call', '#ffb3c7'],
  ['study', 'Study', '#d4f0ff'], ['exam', 'Exam', '#fff0b8'], ['personal', 'Personal', '#d6ffe9'],
];
export const SYSTEMS = ['Cardiology', 'Respiratory', 'Gastroenterology', 'Renal & urology', 'Endocrinology', 'Neurology', 'Haematology & oncology',
  'Infectious diseases', 'Rheumatology & MSK', 'Dermatology', 'Psychiatry', 'Paediatrics', 'Obstetrics & gynaecology', 'General surgery',
  'Emergency medicine', 'Pharmacology', 'ENT & ophthalmology', 'Ethics & law'];
export const SKILLS = ['Venepuncture', 'Cannulation', 'Blood cultures', 'Arterial blood gas', '12-lead ECG', 'Blood pressure', 'Capillary blood glucose',
  'Urinalysis', 'IM / SC injection', 'Urinary catheter', 'Suturing', 'Basic life support'];

const DEFAULT_HABITS = [
  ['No caffeine after 2 pm', 'Sleep'], ['Phone away 30 min before bed', 'Sleep'], ['Proper breakfast before placement', 'Food'],
  ['Protein with every meal', 'Food'], ['Anki reviews done', 'Study'], ['One topic revised', 'Study'], ['Skincare, morning and night', 'Self-care'],
  ['Ten minutes outside', 'Self-care'],
];

export function blank() {
  return {
    v: 2,
    settings: {
      name: 'Ifru', units: 'kg', height: null, wake: '06:30', sleepMin: 7, sleepMax: 9, waterGoal: 8, glassMl: 250,
      readGoal: 20, stepGoal: 8000, weightGoal: null, budget: 0, currency: '$', medalAt: 70, qGoal: 40, ankiGoal: 100, studyGoal: 120,
      qbank: 'Question bank', gradDate: null, focusLen: 25, onboarded: false,
      cats: ['Food', 'Transport', 'Books & kit', 'Shopping', 'Bills', 'Fun', 'Health', 'Other'],
      cards: CARDS.map(([id]) => ({ id, on: !OFF_BY_DEFAULT.includes(id) })),
    },
    habits: DEFAULT_HABITS.map(([name, group], i) => ({ id: 'h' + (i + 1), name, group, days: [0, 1, 2, 3, 4, 5, 6] })),
    topics: SYSTEMS.map((name, i) => ({ id: 't' + (i + 1), name, conf: 0, last: null })),
    skills: SKILLS.map((name, i) => ({ id: 'k' + (i + 1), name, target: 3, log: [], signed: false })),
    rotations: [], cases: [], exams: [], supps: [], events: [], goals: [], wheel: {}, notes: [], people: [], tasks: [],
    weights: [], spend: [], workouts: [], days: {}, scores: {}, updated: 0,
  };
}
export const blankDay = () => ({ sleep: null, water: 0, taken: {}, reading: 0, steps: 0, habits: {}, mood: null, journal: '', focus: 0, q: 0, qRight: 0, anki: 0 });

// Fill anything missing, so older or partial copies keep working.
export function normalize(s) {
  const b = blank();
  const out = { ...b, ...(s || {}) };
  out.settings = { ...b.settings, ...(s && s.settings) };
  const known = new Set(out.settings.cards.map((c) => c.id));
  CARDS.forEach(([id]) => { if (!known.has(id)) out.settings.cards.push({ id, on: !OFF_BY_DEFAULT.includes(id) }); });
  out.settings.cards = out.settings.cards.filter((c) => CARDS.some(([id]) => id === c.id));
  for (const k of Object.keys(b)) if (Array.isArray(b[k]) && !Array.isArray(out[k])) out[k] = b[k];
  if (!out.days || typeof out.days !== 'object') out.days = {};
  return out;
}

// The first version of the page kept { P, D, date } in localStorage.
function fromV1(j) {
  const s = blank(), P = j.P || {};
  s.settings.wake = P.wake || s.settings.wake;
  s.settings.readGoal = P.readGoal || 20;
  ['supps', 'goals', 'notes', 'people'].forEach((k) => { if (Array.isArray(P[k])) s[k] = P[k]; });
  s.events = (P.events || []).map((e) => ({ dur: 60, kind: 'personal', ...e }));
  s.wheel = P.wheel || {};
  s.scores = P.scores || {};
  s.goals = s.goals.map((g) => ({ ...g, area: AREAS.includes(g.area) ? g.area : g.area === 'Work' ? 'Medicine' : 'Health' }));
  s.wheel = {};
  if (j.date && j.D) {
    const d = { ...blankDay(), ...j.D, habits: {} };
    delete d.checks;
    s.days[j.date] = d;
  }
  s.updated = Date.now();
  return s;
}

// ---------- saving ----------
const LS = 'ifru-planner-v2', LS_SYNC = 'ifru-planner-sync', LS_V1 = 'bloom-planner-2027';
export const store = { S: null, user: null, etag: null, base: null, available: false, setup: false, booted: false, status: 'Saved on this device', onChange: () => {}, onStatus: () => {} };

function lsGet(k) { try { return JSON.parse(localStorage.getItem(k) || 'null'); } catch { return null; } }
function lsSet(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch { return false; } }

export function loadLocal() {
  const v2 = lsGet(LS), v1 = v2 ? null : lsGet(LS_V1);
  store.S = normalize(v2 || (v1 ? fromV1(v1) : blank()));
  const sy = lsGet(LS_SYNC);
  if (sy) { store.etag = sy.etag; store.base = sy.base; }
}
function saveLocal() {
  lsSet(LS, store.S);
  lsSet(LS_SYNC, store.user ? { etag: store.etag, base: store.base } : null);
}
function status(t) { store.status = t; store.onStatus(t); }

let timer = 0, pushing = false, again = false;
export function commit() {
  store.S.updated = Date.now();
  saveLocal();
  if (store.user) { clearTimeout(timer); timer = setTimeout(push, 1200); status('Saving…'); }
}

async function api(method, url, payload) {
  const r = await fetch(url, {
    method, credentials: 'same-origin',
    headers: payload ? { 'content-type': 'application/json' } : {},
    body: payload ? JSON.stringify(payload) : undefined,
  });
  let j = {};
  try { j = await r.json(); } catch { /* empty body */ }
  return { ok: r.ok, status: r.status, ...j };
}

async function push() {
  if (!store.user) return;
  if (pushing) { again = true; return; }
  pushing = true;
  try {
    const sending = clone(store.S);
    const r = await api('PUT', '/api/data', { data: sending, etag: store.etag });
    if (r.ok) { store.etag = r.etag; store.base = sending; status('Saved to your account'); }
    else if (r.status === 409) {
      // someone else (another device) saved first: merge both edits, then save again
      const remote = normalize(r.data);
      store.S = normalize(merge3(store.base || remote, store.S, remote));
      store.etag = r.etag; store.base = r.data ? remote : null;
      again = true; store.onChange();
    } else if (r.status === 401) { signedOut(); status('Signed out. Sign in again to keep syncing.'); }
    else status(r.error || 'Couldn\'t save to your account. It\'s safe on this device.');
  } catch { status('Offline. Saved on this device, will sync when you\'re back.'); }
  saveLocal();
  pushing = false;
  if (again) { again = false; push(); }
}

// Pull changes made on another device.
export async function pull() {
  if (!store.user) return;
  try {
    const r = await api('GET', '/api/data');
    if (r.status === 401) { signedOut(); return; }
    if (!r.ok || r.etag === store.etag) return;
    if (r.data) {
      const remote = normalize(r.data);
      const merged = normalize(merge3(store.base || remote, store.S, remote));
      const changedHere = JSON.stringify(merged) !== JSON.stringify(remote);
      store.S = merged; store.etag = r.etag; store.base = remote;
      saveLocal(); store.onChange();
      if (changedHere) push(); else status('Saved to your account');
    }
  } catch { status('Offline. Saved on this device.'); }
}

function signedOut() { store.user = null; store.etag = null; store.base = null; saveLocal(); store.onChange(); }

export async function boot() {
  try {
    const r = await api('GET', '/api/auth');
    store.available = !!r.available; store.setup = !!r.setup;
    if (r.user) { store.user = r.user; await pull(); if (!store.etag) push(); }
    else if (store.etag) { store.etag = null; store.base = null; saveLocal(); }
    status(store.user ? 'Saved to your account' : store.available ? 'Saved on this device. Sign in to sync.' : 'Saved on this device');
  } catch { store.available = false; }
  store.booted = true;
  store.onChange();
}

// Returns { error } or { ok, choice? } where choice means both this device and the account have data.
export async function auth(action, fields) {
  let r;
  try { r = await api('POST', '/api/auth', { action, ...fields }); } catch { return { error: 'Can\'t reach the server. Check your connection.' }; }
  if (!r.ok) return { error: r.error || 'Something went wrong.' };
  if (action === 'logout' || action === 'delete') {
    store.user = null; store.etag = null; store.base = null;
    store.S = blank(); lsSet(LS, store.S); lsSet(LS_SYNC, null);
    if (action === 'delete') store.setup = true;
    status('Signed out'); store.onChange(); return { ok: true };
  }
  store.user = r.user;
  if (action === 'signup') { store.setup = false; store.etag = null; store.base = null; await push(); store.onChange(); return { ok: true }; }
  if (action === 'login') {
    const d = await api('GET', '/api/data');
    if (!d.data) { store.etag = null; store.base = null; await push(); store.onChange(); return { ok: true }; }
    const hasLocal = store.S.updated > 0 && JSON.stringify(normalize(d.data)) !== JSON.stringify(store.S);
    store.etag = d.etag; store.base = normalize(d.data);
    if (hasLocal) return { ok: true, choice: true };
    store.S = normalize(d.data); saveLocal(); status('Saved to your account'); store.onChange(); return { ok: true };
  }
  store.onChange();
  return { ok: true };
}

// After login when this device also had data: 'merge' both, or use the 'account' copy only.
export function resolveLogin(choice) {
  store.S = choice === 'merge' ? normalize(merge3({}, store.S, store.base)) : clone(store.base);
  saveLocal(); store.onChange();
  if (choice === 'merge') commit();
}

export function replaceAll(data) { store.S = normalize(data); commit(); store.onChange(); }

export function startSyncLoop() {
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible') pull(); });
  window.addEventListener('online', () => { if (store.user) push(); });
  setInterval(() => { if (document.visibilityState === 'visible') pull(); }, 60000);
}

export const newId = uid;
export const dayOf = (S, d = today()) => ({ ...blankDay(), ...(S.days[d] || {}) });
export const mutDay = (S, d = today()) => (S.days[d] = { ...blankDay(), ...(S.days[d] || {}) });
