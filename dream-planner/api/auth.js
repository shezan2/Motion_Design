// Accounts. This planner belongs to one person: the first account created
// becomes the owner, and sign-up closes after that.
import crypto from 'node:crypto';
import {
  readDoc, writeDoc, deleteDoc, hashPassword, checkPassword, sessionCookie, clearCookie,
  currentUser, json, body, userKey, OWNER_KEY, configured, publicUser, Conflict, useRequest,
} from './_lib.js';

const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const LOCK_AFTER = 8, LOCK_MS = 15 * 60 * 1000;

export async function GET(req) {
  useRequest(req);
  if (!configured()) return json({ user: null, setup: false, available: false });
  const [u, owner] = await Promise.all([currentUser(req), readDoc(OWNER_KEY)]);
  return json({ user: u ? publicUser(u) : null, setup: !owner, available: true });
}

export async function POST(req) {
  useRequest(req);
  if (!configured()) return json({ error: 'Accounts are not set up on this server.' }, 503);
  const b = await body(req);
  if (!b || typeof b.action !== 'string') return json({ error: 'Bad request.' }, 400);
  const email = String(b.email || '').trim().toLowerCase();
  const password = String(b.password || '');

  if (b.action === 'signup') {
    if (await readDoc(OWNER_KEY)) return json({ error: 'This planner already has its owner. Sign in instead.' }, 403);
    if (!EMAIL.test(email)) return json({ error: 'Enter a valid email address.' }, 400);
    if (password.length < 8 || password.length > 200) return json({ error: 'Use a password of at least 8 characters.' }, 400);
    const id = crypto.randomBytes(12).toString('hex');
    const user = { id, email, name: String(b.name || '').trim().slice(0, 60), created: Date.now(), sv: 0, fails: 0, lockUntil: 0, ...(await hashPassword(password)) };
    try { await writeDoc(OWNER_KEY, { id, created: user.created }, { create: true }); }
    catch (e) { if (e instanceof Conflict) return json({ error: 'This planner already has its owner. Sign in instead.' }, 403); throw e; }
    const key = userKey(email);
    await writeDoc(key, user);
    return json({ user: publicUser(user) }, 200, { 'set-cookie': sessionCookie({ ...user, key }) });
  }

  if (b.action === 'login') {
    const key = userKey(email);
    const doc = EMAIL.test(email) ? await readDoc(key) : null;
    if (!doc) return json({ error: 'That email and password don\'t match.' }, 401);
    const u = doc.data;
    if (u.lockUntil > Date.now()) return json({ error: 'Too many tries. Wait 15 minutes and try again.' }, 429);
    if (!(await checkPassword(password, u.salt, u.hash))) {
      u.fails = (u.fails || 0) + 1;
      if (u.fails >= LOCK_AFTER) { u.fails = 0; u.lockUntil = Date.now() + LOCK_MS; }
      await writeDoc(key, u).catch(() => {});
      return json({ error: 'That email and password don\'t match.' }, 401);
    }
    if (u.fails || u.lockUntil) { u.fails = 0; u.lockUntil = 0; await writeDoc(key, u).catch(() => {}); }
    return json({ user: publicUser(u) }, 200, { 'set-cookie': sessionCookie({ ...u, key }) });
  }

  if (b.action === 'logout') return json({ ok: true }, 200, { 'set-cookie': clearCookie() });

  const me = await currentUser(req);
  if (!me) return json({ error: 'Please sign in again.' }, 401);
  const { key, etag, ...stored } = me;

  if (b.action === 'profile') {
    stored.name = String(b.name || '').trim().slice(0, 60);
    await writeDoc(key, stored);
    return json({ user: publicUser(stored) });
  }
  if (b.action === 'password') {
    if (!(await checkPassword(String(b.current || ''), stored.salt, stored.hash))) return json({ error: 'Your current password isn\'t right.' }, 401);
    const next = String(b.next || '');
    if (next.length < 8 || next.length > 200) return json({ error: 'Use a new password of at least 8 characters.' }, 400);
    Object.assign(stored, await hashPassword(next), { sv: (stored.sv || 0) + 1 });
    await writeDoc(key, stored);
    // other devices are signed out; this one gets a fresh cookie
    return json({ user: publicUser(stored) }, 200, { 'set-cookie': sessionCookie({ ...stored, key }) });
  }
  if (b.action === 'delete') {
    if (!(await checkPassword(password, stored.salt, stored.hash))) return json({ error: 'That password isn\'t right.' }, 401);
    await deleteDoc('data/' + stored.id + '.json');
    await deleteDoc(key);
    await deleteDoc(OWNER_KEY);
    return json({ ok: true }, 200, { 'set-cookie': clearCookie() });
  }
  return json({ error: 'Unknown action.' }, 400);
}
