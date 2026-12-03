// POST /api/digest-subscribe — sign-up form of /arxiv-digest (double opt-in).
//
// Checks every field again on the server, blocks spam like the contact form (honeypot,
// minimum time on the page, 5 sign-ups per hour per visitor) and caps confirmation emails
// per day so the shared Resend quota stays free for licence emails. Nothing is subscribed
// yet: the profile waits in KV for 48 h until the visitor clicks the link in the email.
// The answer never reveals whether an address is already subscribed.
import {
  ARXIV_ID_RE, CAT_RE, EMAIL_RE, LIMITS, confirmationEmail, json, pickLang, sendEmail, sha256, siteUrl, token, underLimit,
} from '../_lib/digest.js';

const clean = (s, max) => String(s ?? '').replace(/[\u0000-\u001f\u007f]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, max);
const list = (v) => (Array.isArray(v) ? v : String(v ?? '').split(/[\n,;]+/));

export async function onRequestPost({ request, env }) {
  let d;
  try {
    const type = request.headers.get('Content-Type') || '';
    d = type.includes('application/json') ? await request.json() : Object.fromEntries(await request.formData());
  } catch {
    return json({ ok: false, error: 'bad_request' }, 400);
  }

  // Spam traps: answer "ok" so bots learn nothing, but store and send nothing.
  const age = Date.now() - Number(d.t || 0);
  if (d.website || !d.t || age < 3000) return json({ ok: true });
  if (age > 24 * 3600 * 1000) return json({ ok: false, error: 'stale' }, 409);

  const sub = {
    email: clean(d.email, 254).toLowerCase(),
    name: clean(d.name, LIMITS.name),
    lang: pickLang(d.lang),
    categories: [...new Set(list(d.categories).map((c) => clean(c, 40)).filter((c) => CAT_RE.test(c)))].slice(0, LIMITS.categories),
    themes: list(d.topics).map((t) => clean(t, LIMITS.topic)).filter((t) => t.length >= 3).slice(0, LIMITS.topics),
    seed_arxiv_ids: [...new Set(list(d.papers).map((p) => clean(p, 30).replace(/^arxiv:/i, '').replace(/^https?:\/\/arxiv\.org\/abs\//, '')).filter((p) => ARXIV_ID_RE.test(p)))].slice(0, LIMITS.seeds),
    consent: d.consent === true || d.consent === 'on' || d.consent === 'true',
  };

  const errors = {};
  if (!EMAIL_RE.test(sub.email)) errors.email = 'invalid';
  if (!sub.categories.length) errors.categories = 'required';
  if (!sub.themes.length) errors.topics = 'required';
  if (!sub.consent) errors.consent = 'required';
  if (Object.keys(errors).length) return json({ ok: false, error: 'validation', fields: errors }, 422);

  const kv = env.ORDERS;
  if (!kv || !env.RESEND_API_KEY) return json({ ok: false, error: 'unavailable' }, 503);

  const ip = request.headers.get('CF-Connecting-IP') || 'unknown';
  const hour = new Date().toISOString().slice(0, 13);
  const ipKey = 'digest:rl:ip:' + (await sha256((env.RATE_SALT || 'dqs') + ip + hour));
  if (!(await underLimit(kv, ipKey, LIMITS.perHour, 3600))) return json({ ok: false, error: 'rate_limited' }, 429);
  const dayKey = 'digest:rl:day:' + new Date().toISOString().slice(0, 10);
  if (!(await underLimit(kv, dayKey, Number(env.DIGEST_CONFIRMATIONS_PER_DAY || LIMITS.confirmationsPerDay), 86400 * 2)))
    return json({ ok: false, error: 'busy' }, 503);

  const t = token();
  const pending = { ...sub, consent_at: new Date().toISOString(), consent_lang_page: pickLang(d.page_lang) };
  await kv.put('digest:pending:' + t, JSON.stringify(pending), { expirationTtl: 48 * 3600 });

  const confirmUrl = `${siteUrl(env, request)}/api/digest-confirm?t=${t}&lang=${sub.lang}`;
  const mail = confirmationEmail(sub.lang, sub, confirmUrl);
  const sent = await sendEmail(env, { to: sub.email, ...mail });
  if (!sent) {
    await kv.delete('digest:pending:' + t);
    return json({ ok: false, error: 'send_failed' }, 502);
  }
  return json({ ok: true });
}

export async function onRequest() {
  return json({ ok: false, error: 'method_not_allowed' }, 405);
}
