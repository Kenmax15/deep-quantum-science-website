// GET /api/digest-confirm?t=<token> — the link in the confirmation email.
// Moves the pending profile to the confirmed subscribers and answers with a page written
// to the subscriber, in the language they chose. A confirmed sign-up with the same address
// replaces the earlier profile (that is how subscribers change their topics or language).
import { T, page, pickLang, subscriberId, siteUrl, token } from '../_lib/digest.js';

export async function onRequestGet({ request, env }) {
  const url = new URL(request.url);
  const t = (url.searchParams.get('t') || '').replace(/[^a-f0-9]/g, '').slice(0, 64);
  const home = siteUrl(env, request);
  const kv = env.ORDERS;
  const raw = t && kv ? await kv.get('digest:pending:' + t) : null;
  if (!raw) {
    const lang = pickLang(url.searchParams.get('lang') || (request.headers.get('Accept-Language') || '').slice(0, 2));
    const L = T[lang];
    return page(lang, { title: L.expiredTitle, text: L.expiredText, button: { href: home + '/arxiv-digest', label: L.signUpAgain }, home }, 410);
  }
  const p = JSON.parse(raw);
  const id = await subscriberId(p.email);
  const old = await kv.get('digest:sub:' + id, 'json');
  const sub = {
    email: p.email, name: p.name, lang: pickLang(p.lang),
    categories: p.categories, themes: p.themes, seed_arxiv_ids: p.seed_arxiv_ids,
    unsub: old?.unsub || token(),
    consent_at: p.consent_at, confirmed_at: new Date().toISOString(),
    created_at: old?.created_at || new Date().toISOString(),
  };
  await kv.put('digest:sub:' + id, JSON.stringify(sub));
  await kv.delete('digest:pending:' + t);
  const L = T[sub.lang];
  return page(sub.lang, { title: L.okTitle(sub.name), text: L.okText(sub.email), note: L.okNote, home });
}

export async function onRequest() {
  return new Response('Method not allowed', { status: 405 });
}
