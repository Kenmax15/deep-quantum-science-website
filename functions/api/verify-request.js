// POST /api/verify-request — request form of /verify (double opt-in, like the arXiv digest).
// Checks the fields, the arXiv identifier and the author list, then emails a confirmation link.
// Nothing is queued or charged before the requester clicks that link.
import {
  EMAIL_RE, T, arxivMeta, cleanId, confirmEmail, freeAvailable, json, matchAuthor, pickLang, price, putJob, sendEmail,
  sha256, siteUrl, token, underLimit, verifyFrom,
} from '../_lib/verify.js';

const clean = (s, max) => String(s ?? '').replace(/[\u0000-\u001f\u007f]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, max);

export async function onRequestPost({ request, env }) {
  let d;
  try {
    const type = request.headers.get('Content-Type') || '';
    d = type.includes('application/json') ? await request.json() : Object.fromEntries(await request.formData());
  } catch {
    return json({ ok: false, error: 'bad_request' }, 400);
  }
  const age = Date.now() - Number(d.t || 0);
  if (d.website || !d.t || age < 3000) return json({ ok: true, free: false });       // spam trap
  if (age > 24 * 3600 * 1000) return json({ ok: false, error: 'stale' }, 409);

  const lang = pickLang(d.lang);
  const req = {
    email: clean(d.email, 254).toLowerCase(),
    name: clean(d.name, 120),
    arxiv: cleanId(d.arxiv),
    author: d.author === true || d.author === 'on' || d.author === 'true',
    consent: d.consent === true || d.consent === 'on' || d.consent === 'true',
    note: clean(d.note, 1000),
  };
  const errors = {};
  if (!EMAIL_RE.test(req.email)) errors.email = 'invalid';
  if (req.name.length < 3) errors.name = 'required';
  if (!req.arxiv) errors.arxiv = 'invalid';
  if (!req.consent) errors.consent = 'required';
  if (Object.keys(errors).length) return json({ ok: false, error: 'validation', fields: errors }, 422);

  const kv = env.ORDERS;
  if (!kv || !env.RESEND_API_KEY) return json({ ok: false, error: 'unavailable' }, 503);
  const ip = request.headers.get('CF-Connecting-IP') || 'unknown';
  const hour = new Date().toISOString().slice(0, 13);
  if (!(await underLimit(kv, 'verify:rl:ip:' + (await sha256((env.RATE_SALT || 'dqs') + ip + hour)), 4, 3600)))
    return json({ ok: false, error: 'rate_limited' }, 429);
  if (!(await underLimit(kv, 'verify:rl:day:' + new Date().toISOString().slice(0, 10), Number(env.VERIFY_REQUESTS_PER_DAY || 30), 2 * 86400)))
    return json({ ok: false, error: 'busy' }, 503);

  const meta = await arxivMeta(req.arxiv);
  if (!meta) return json({ ok: false, error: 'validation', fields: { arxiv: 'not_found' } }, 422);

  const job = {
    id: token().slice(0, 20), arxiv: req.arxiv, title: meta.title, authors: meta.authors.slice(0, 50),
    name: req.name, email: req.email, lang, note: req.note,
    claims_author: req.author, author_match: req.author ? matchAuthor(req.name, meta.authors) : null,
    status: 'pending_email', pay_key: token(), consent_at: new Date().toISOString(), created_at: new Date().toISOString(),
  };
  const free = await freeAvailable(env, kv, job);
  await putJob(kv, job);
  const t = token();
  await kv.put('verify:confirm:' + t, job.id, { expirationTtl: 48 * 3600 });
  const mail = confirmEmail(lang, job, `${siteUrl(env, request)}/api/verify-confirm?t=${t}`, free, price(env).value);
  if (!(await sendEmail(env, { to: job.email, ...mail, from: verifyFrom(env) }))) {
    await kv.delete('verify:confirm:' + t);
    return json({ ok: false, error: 'send_failed' }, 502);
  }
  return json({ ok: true, free, title: meta.title, author_found: Boolean(job.author_match) });
}

export async function onRequest() {
  return json({ ok: false, error: 'method_not_allowed' }, 405);
}
