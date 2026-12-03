// /api/digest-unsubscribe?id=<id>&t=<token> — link at the bottom of every digest.
//   GET  shows a page asking to confirm (link scanners in mail systems only make GET requests,
//        so they cannot unsubscribe anyone by accident);
//   POST unsubscribes and deletes the profile. Mail apps use the same POST for one-click
//        unsubscribe (List-Unsubscribe-Post header, RFC 8058).
import { T, page, pickLang, siteUrl } from '../_lib/digest.js';

async function load(request, env) {
  const url = new URL(request.url);
  const id = (url.searchParams.get('id') || '').replace(/[^a-f0-9]/g, '').slice(0, 64);
  const t = (url.searchParams.get('t') || '').replace(/[^a-f0-9]/g, '').slice(0, 64);
  const sub = id && t && env.ORDERS ? await env.ORDERS.get('digest:sub:' + id, 'json') : null;
  const valid = sub && sub.unsub === t;
  const lang = valid ? sub.lang : pickLang(url.searchParams.get('lang') || (request.headers.get('Accept-Language') || '').slice(0, 2));
  return { id, sub: valid ? sub : null, lang, url, home: siteUrl(env, request) };
}

export async function onRequestGet({ request, env }) {
  const { sub, lang, url, home } = await load(request, env);
  const L = T[lang];
  if (!sub) return page(lang, { title: L.unsubGone, text: L.unsubGoneText, home }, 404);
  return page(lang, { title: L.unsubAsk(sub.name), text: L.unsubAskText, form: { action: url.pathname + url.search, label: L.unsubButton }, home });
}

export async function onRequestPost({ request, env }) {
  const { id, sub, lang, home } = await load(request, env);
  const L = T[lang];
  if (sub) await env.ORDERS.delete('digest:sub:' + id);
  return page(lang, sub ? { title: L.unsubDone(sub.name), text: L.unsubDoneText, home } : { title: L.unsubGone, text: L.unsubGoneText, home });
}
