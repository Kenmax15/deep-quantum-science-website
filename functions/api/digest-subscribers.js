// GET /api/digest-subscribers — list of confirmed subscribers for the daily sending job.
// Only answers with the secret DIGEST_EXPORT_TOKEN (Authorization: Bearer …), which is stored
// in the Cloudflare project and in the GitHub Actions secrets, never in this repository.
import { json } from '../_lib/digest.js';

function same(a, b) {
  if (!a || !b || a.length !== b.length) return false;
  let r = 0;
  for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return r === 0;
}

export async function onRequestGet({ request, env }) {
  const auth = (request.headers.get('Authorization') || '').replace(/^Bearer\s+/i, '');
  if (!env.DIGEST_EXPORT_TOKEN || env.DIGEST_EXPORT_TOKEN.length < 32 || !same(auth, env.DIGEST_EXPORT_TOKEN))
    return json({ error: 'unauthorized' }, 401);
  const kv = env.ORDERS;
  if (!kv) return json({ error: 'unavailable' }, 503);
  const subscribers = [];
  let cursor;
  do {
    const page = await kv.list({ prefix: 'digest:sub:', cursor });
    for (const k of page.keys) {
      const s = await kv.get(k.name, 'json');
      if (s) subscribers.push({ id: k.name.slice('digest:sub:'.length), ...s });
    }
    cursor = page.list_complete ? undefined : page.cursor;
  } while (cursor);
  return json({ subscribers });
}

export async function onRequest() {
  return json({ error: 'method_not_allowed' }, 405);
}
