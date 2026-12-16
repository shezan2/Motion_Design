// Shared helpers for the API routes: storage, passwords and sessions.
// Files in /api that start with "_" are not deployed as routes.
import crypto from 'node:crypto';
import fs from 'node:fs/promises';
import path from 'node:path';
import { AsyncLocalStorage } from 'node:async_hooks';
import { put, get, del, BlobPreconditionFailedError } from '@vercel/blob';

// Blob access: a read-write token, or (newer stores) BLOB_STORE_ID plus the
// OIDC token Vercel sends with each request in the x-vercel-oidc-token header.
const HAS_BLOB = Boolean(process.env.BLOB_READ_WRITE_TOKEN || process.env.BLOB_STORE_ID);
// Local development stores documents as files when no Blob store is set.
const LOCAL = !HAS_BLOB && process.env.BLOOM_LOCAL_STORE;
const reqCtx = new AsyncLocalStorage();
// Call at the start of every handler.
export function useRequest(req) { reqCtx.enterWith({ oidc: req.headers.get('x-vercel-oidc-token') || '' }); }
function blobAuth() {
  const oidcToken = reqCtx.getStore()?.oidc || process.env.VERCEL_OIDC_TOKEN;
  const storeId = process.env.BLOB_STORE_ID;
  return oidcToken && storeId ? { oidcToken, storeId } : {};
}
const SECRET = process.env.AUTH_SECRET || (LOCAL ? 'local-dev-secret' : '');

export class Conflict extends Error { constructor() { super('conflict'); this.conflict = true; } }

const md5 = (s) => crypto.createHash('md5').update(s).digest('hex');

export async function readDoc(key) {
  if (LOCAL) {
    try {
      const t = await fs.readFile(path.join(LOCAL, key), 'utf8');
      return { data: JSON.parse(t), etag: md5(t) };
    } catch (e) { if (e.code === 'ENOENT') return null; throw e; }
  }
  const r = await get(key, { access: 'private', useCache: false, ...blobAuth() });
  if (!r || r.statusCode !== 200) return null;
  const text = await new Response(r.stream).text();
  return { data: JSON.parse(text), etag: r.blob.etag };
}

// etag given: only write if the stored copy still has it.
// create: only write if nothing is stored yet. Neither: overwrite.
export async function writeDoc(key, data, { etag = null, create = false } = {}) {
  const body = JSON.stringify(data);
  if (LOCAL) {
    const cur = await readDoc(key);
    if (create && cur) throw new Conflict();
    if (etag && (!cur || cur.etag !== etag)) throw new Conflict();
    await fs.mkdir(path.dirname(path.join(LOCAL, key)), { recursive: true });
    await fs.writeFile(path.join(LOCAL, key), body);
    return md5(body);
  }
  const opts = { ...blobAuth(), access: 'private', contentType: 'application/json', addRandomSuffix: false, cacheControlMaxAge: 60 };
  if (etag) opts.ifMatch = etag; else if (!create) opts.allowOverwrite = true;
  try {
    const r = await put(key, body, opts);
    return r.etag;
  } catch (e) {
    if (e instanceof BlobPreconditionFailedError || /already exists/i.test(e.message || '')) throw new Conflict();
    throw e;
  }
}

export async function deleteDoc(key) {
  if (LOCAL) { await fs.rm(path.join(LOCAL, key), { force: true }); return; }
  await del(key, blobAuth());
}

// ---------- passwords ----------
const scrypt = (pw, salt) => new Promise((res, rej) =>
  crypto.scrypt(pw, salt, 64, { N: 16384, r: 8, p: 1 }, (e, k) => (e ? rej(e) : res(k))));

export async function hashPassword(pw) {
  const salt = crypto.randomBytes(16).toString('hex');
  return { salt, hash: (await scrypt(pw, salt)).toString('hex') };
}
export async function checkPassword(pw, salt, hash) {
  const k = await scrypt(pw, salt);
  const h = Buffer.from(hash, 'hex');
  return h.length === k.length && crypto.timingSafeEqual(h, k);
}

// ---------- sessions: signed cookie ----------
const b64u = (s) => Buffer.from(s).toString('base64url');
const hmac = (s) => crypto.createHmac('sha256', SECRET).update(s).digest('base64url');
const MAX_AGE = 60 * 60 * 24 * 60; // 60 days

export function sessionCookie(user) {
  const p = b64u(JSON.stringify({ k: user.key, u: user.id, v: user.sv || 0, e: Date.now() + MAX_AGE * 1000 }));
  return `bloom_s=${p}.${hmac(p)}; Path=/; HttpOnly; SameSite=Lax; Max-Age=${MAX_AGE}${LOCAL ? '' : '; Secure'}`;
}
export const clearCookie = () => `bloom_s=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0${LOCAL ? '' : '; Secure'}`;

function readSession(req) {
  if (!SECRET) return null;
  const m = (req.headers.get('cookie') || '').match(/(?:^|;\s*)bloom_s=([^;]+)/);
  if (!m) return null;
  const [p, sig] = m[1].split('.');
  if (!p || !sig) return null;
  const want = Buffer.from(hmac(p)), got = Buffer.from(sig);
  if (want.length !== got.length || !crypto.timingSafeEqual(want, got)) return null;
  try {
    const s = JSON.parse(Buffer.from(p, 'base64url').toString());
    return s.e > Date.now() ? s : null;
  } catch { return null; }
}

export const userKey = (email) => 'users/' + crypto.createHash('sha256').update(email.trim().toLowerCase()).digest('hex') + '.json';
export const OWNER_KEY = 'meta/owner.json';

// The signed-in user, checked against the stored account (so a password change signs out other devices).
export async function currentUser(req) {
  const s = readSession(req);
  if (!s) return null;
  const doc = await readDoc(s.k);
  if (!doc || doc.data.id !== s.u || (doc.data.sv || 0) !== s.v) return null;
  return { ...doc.data, key: s.k, etag: doc.etag };
}

export const json = (obj, status = 200, headers = {}) => new Response(JSON.stringify(obj), {
  status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store', ...headers },
});

// Writes must be JSON: a cross-site form cannot send that without a CORS preflight.
export async function body(req) {
  if (!(req.headers.get('content-type') || '').includes('application/json')) return null;
  try { return await req.json(); } catch { return null; }
}

export const configured = () => Boolean(SECRET && (LOCAL || HAS_BLOB));
export const publicUser = (u) => ({ name: u.name, email: u.email, created: u.created });
