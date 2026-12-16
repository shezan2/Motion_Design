// Small helpers shared by the app.
export const $ = (id) => document.getElementById(id);
export const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
export const pad = (n) => String(n).padStart(2, '0');
export const ymd = (d) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
export const parseYmd = (s) => { const [a, b, c] = String(s).split('-').map(Number); return new Date(a, b - 1, c); };
export const addDays = (d, n) => { const x = new Date(d.getFullYear(), d.getMonth(), d.getDate()); x.setDate(x.getDate() + n); return x; };
export const monday = (d) => addDays(d, -((d.getDay() + 6) % 7));
export const today = () => ymd(new Date());
export const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
export const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
export const daysBetween = (a, b) => Math.round((parseYmd(b) - parseYmd(a)) / 864e5);
export const clone = (x) => JSON.parse(JSON.stringify(x));

export const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
export const DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
export const LONGDAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];

export const fmtDate = (s, long) => {
  const d = parseYmd(s);
  return `${(long ? LONGDAYS[d.getDay()] : LONGDAYS[d.getDay()].slice(0, 3))} ${d.getDate()} ${MON[d.getMonth()]}`;
};
export const fmtDay = (s) => { const d = parseYmd(s); return `${d.getDate()} ${MON[d.getMonth()]} ${d.getFullYear()}`; };
export const relDay = (s) => {
  const n = daysBetween(today(), s);
  return n === 0 ? 'today' : n === 1 ? 'tomorrow' : n === -1 ? 'yesterday' : n < 0 ? `${-n} days ago` : `in ${n} days`;
};
export const plural = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;
export const num = (v) => { const n = parseFloat(String(v).replace(',', '.')); return Number.isFinite(n) ? n : null; };

// ---------- dot-matrix digits ----------
const G = {
  '0': ['01110', '10001', '10011', '10101', '11001', '10001', '01110'], '1': ['00100', '01100', '00100', '00100', '00100', '00100', '01110'],
  '2': ['01110', '10001', '00001', '00010', '00100', '01000', '11111'], '3': ['11111', '00010', '00100', '00010', '00001', '10001', '01110'],
  '4': ['00010', '00110', '01010', '10010', '11111', '00010', '00010'], '5': ['11111', '10000', '11110', '00001', '00001', '10001', '01110'],
  '6': ['00110', '01000', '10000', '11110', '10001', '10001', '01110'], '7': ['11111', '00001', '00010', '00100', '01000', '01000', '01000'],
  '8': ['01110', '10001', '10001', '01110', '10001', '10001', '01110'], '9': ['01110', '10001', '10001', '01111', '00001', '00010', '01100'],
  ':': ['0', '0', '1', '0', '1', '0', '0'], '.': ['0', '0', '0', '0', '0', '0', '1'], '-': ['000', '000', '000', '111', '000', '000', '000'],
};
export function dotText(str) {
  let x = 0, s = '';
  for (const ch of String(str)) {
    const g = G[ch]; if (!g) { x += 2; continue; }
    g.forEach((row, r) => [...row].forEach((c, i) => { s += `<circle cx="${x + i + 0.5}" cy="${r + 0.5}" r="${c === '1' ? 0.43 : 0.17}" class="${c === '1' ? 'on' : 'off'}"/>`; }));
    x += g[0].length + 1;
  }
  return { w: Math.max(x - 1, 1), s };
}
export const dotSvg = (str, h) => { const t = dotText(str); return `<svg class="dots" viewBox="0 0 ${t.w} 7" style="height:${h}px;width:${(t.w / 7 * h).toFixed(1)}px" aria-hidden="true">${t.s}</svg>`; };

// ---------- "dentist Tue 4pm" -> { title, date | days, time } ----------
const DAYRE = /\b(mon|tue|tues|wed|thu|thur|thurs|fri|sat|sun)(day|sday|nesday|rsday|urday)?s?\b/gi;
const MONRE = /\b(\d{1,2})(?:st|nd|rd|th)?\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\b|\b(jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\s+(\d{1,2})(?:st|nd|rd|th)?\b/i;
export function parseWhen(raw, { needTime = true } = {}) {
  const now = new Date();
  let t = ' ' + raw.trim() + ' ', days = [], date = null, time = null, every = false;
  t = t.replace(/\b(every|each)\b/gi, () => { every = true; return ' '; });
  t = t.replace(/\b(today|tonight|tomorrow|tmrw)\b/gi, (m) => { date = ymd(addDays(now, /^t(om|mrw)/i.test(m) ? 1 : 0)); if (/^ton/i.test(m)) time = '19:00'; return ' '; });
  t = t.replace(/\bnext week\b/gi, () => { date = ymd(addDays(monday(now), 7)); return ' '; });
  t = t.replace(/\bin (\d{1,3}) days?\b/gi, (m, n) => { date = ymd(addDays(now, +n)); return ' '; });
  t = t.replace(MONRE, (m, d1, m1, m2, d2) => {
    const mi = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'].indexOf((m1 || m2).slice(0, 3).toLowerCase());
    let d = new Date(now.getFullYear(), mi, +(d1 || d2));
    if (ymd(d) < ymd(now)) d = new Date(now.getFullYear() + 1, mi, +(d1 || d2));
    date = ymd(d); return ' ';
  });
  t = t.replace(DAYRE, (m, a) => { days.push(['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'].indexOf(a.slice(0, 3).toLowerCase())); return ' '; });
  t = t.replace(/\b(\d{1,2})(?:[:.](\d{2}))?\s*(am|pm)\b|\b(\d{1,2})[:.](\d{2})\b|\b(noon|midday)\b/i, (m, h, mi, ap, h2, mi2, noon) => {
    let hh, mm;
    if (noon) { hh = 12; mm = 0; } else if (ap) { hh = (+h % 12) + (ap.toLowerCase() === 'pm' ? 12 : 0); mm = +(mi || 0); } else { hh = +h2; mm = +mi2; }
    if (hh < 24 && mm < 60) time = `${pad(hh)}:${pad(mm)}`;
    return ' ';
  });
  for (let k = 0; k < 3; k++) t = t.replace(/\s(at|on|and|by|due|in the|,)(?=\s)/gi, ' ');
  let title = t.replace(/\s+/g, ' ').trim().replace(/^(at|on|and|by)\s|\s(at|on|and|by)$/gi, '').trim();
  if (!title) return { err: 'Add what it is too, for example "ward round Tue 8am".' };
  title = title[0].toUpperCase() + title.slice(1);
  const guessed = !time;
  if (needTime) time = time || '09:00';
  days = [...new Set(days.filter((i) => i >= 0))];
  if (days.length && (every || days.length > 1)) return { title, time, days: days.sort(), guessed };
  if (days.length && !date) { const td = (now.getDay() + 6) % 7; date = ymd(addDays(now, (days[0] - td + 7) % 7)); }
  return { title, time, date, guessed };
}

// ---------- three-way merge of two edited copies of the same planner ----------
const eq = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const isObj = (x) => x && typeof x === 'object' && !Array.isArray(x);
const idArr = (x) => Array.isArray(x) && x.every((i) => isObj(i) && 'id' in i);
export function merge3(b, l, r) {
  if (eq(l, r)) return l;
  if (eq(b, l)) return r;
  if (eq(b, r)) return l;
  if (isObj(l) && isObj(r)) {
    const bb = isObj(b) ? b : {}, out = {};
    for (const k of new Set([...Object.keys(l), ...Object.keys(r)])) {
      const inL = k in l, inR = k in r, inB = k in bb;
      if (inL && inR) out[k] = merge3(bb[k], l[k], r[k]);
      else if (inL) { if (!inB || !eq(bb[k], l[k])) out[k] = l[k]; }
      else if (!inB || !eq(bb[k], r[k])) out[k] = r[k];
    }
    return out;
  }
  if (idArr(l) && idArr(r)) {
    const bm = new Map((idArr(b) ? b : []).map((i) => [i.id, i])), lm = new Map(l.map((i) => [i.id, i])), rm = new Map(r.map((i) => [i.id, i]));
    const out = [];
    for (const i of l) {
      if (rm.has(i.id)) out.push(merge3(bm.get(i.id), i, rm.get(i.id)));
      else if (!bm.has(i.id) || !eq(bm.get(i.id), i)) out.push(i);
    }
    for (const i of r) if (!lm.has(i.id) && (!bm.has(i.id) || !eq(bm.get(i.id), i))) out.push(i);
    return out;
  }
  return l;
}
