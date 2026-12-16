// The planner itself: one private document per account.
import { readDoc, writeDoc, currentUser, json, body, Conflict, useRequest } from './_lib.js';

const MAX = 3_500_000; // bytes, below the platform's request limit

export async function GET(req) {
  useRequest(req);
  const me = await currentUser(req);
  if (!me) return json({ error: 'Please sign in.' }, 401);
  const doc = await readDoc('data/' + me.id + '.json');
  return json({ data: doc ? doc.data : null, etag: doc ? doc.etag : null });
}

export async function PUT(req) {
  useRequest(req);
  const me = await currentUser(req);
  if (!me) return json({ error: 'Please sign in.' }, 401);
  const b = await body(req);
  if (!b || !b.data || typeof b.data !== 'object' || Array.isArray(b.data)) return json({ error: 'Bad request.' }, 400);
  if (JSON.stringify(b.data).length > MAX) return json({ error: 'Your planner is too big to save. Export it and clear old entries.' }, 413);
  const key = 'data/' + me.id + '.json';
  try {
    const etag = await writeDoc(key, b.data, b.etag ? { etag: String(b.etag) } : { create: true });
    return json({ etag });
  } catch (e) {
    if (!(e instanceof Conflict)) throw e;
    const cur = await readDoc(key);
    return json({ error: 'conflict', data: cur ? cur.data : null, etag: cur ? cur.etag : null }, 409);
  }
}
