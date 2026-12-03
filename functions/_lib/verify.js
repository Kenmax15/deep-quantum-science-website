// Shared code for the paper verification service (/verify).
//
// An author asks for an independent check of the analytical calculations of an arXiv paper.
// Each author gets one paper checked free; further papers (and requests by non-authors) are paid
// through PayPal. The check itself runs in GitHub Actions (.github/workflows/paper-verification.yml),
// which only ever sees the job id and the arXiv identifier, never names or email addresses.
// The finished PDF comes back here; the owner reviews it and releases it to the requester.
//
// Storage: KV namespace ORDERS, prefix "verify:".
//   verify:job:<id>        the request (see newJob); kept 180 days
//   verify:confirm:<token> → job id, until the email address is confirmed (48 h)
//   verify:pdf:<id>        the report, base64 (60 days)
//   verify:release:<token> → job id, link for the owner to send the report
//   verify:free:e:<hash>   the free check of this email address is used
//   verify:free:n:<hash>   the free check of this author name is used
//   verify:freecount:<YYYY-MM>, verify:rl:*  counters
import { EMAIL_RE, esc, sendEmail, sha256, siteUrl, token } from './digest.js';

export { esc, sendEmail, sha256, siteUrl, token, EMAIL_RE };
export const NEW_ID_RE = /^\d{4}\.\d{4,5}(v\d+)?$/;
export const OLD_ID_RE = /^[a-z-]+(\.[A-Z]{2})?\/\d{7}(v\d+)?$/;
export const JOB_TTL = 180 * 86400;
export const price = (env) => ({ value: String(env.VERIFY_PRICE_EUR || '49.00'), currency_code: 'EUR' });
export const pickLang = (l) => (String(l || '').slice(0, 2) === 'de' ? 'de' : 'en');
export const json = (body, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });

export function cleanId(raw) {
  const s = String(raw || '').trim().replace(/^arxiv:/i, '').replace(/^https?:\/\/(www\.)?arxiv\.org\/(abs|pdf)\//i, '').replace(/\.pdf$/i, '');
  return NEW_ID_RE.test(s) || OLD_ID_RE.test(s) ? s : null;
}

const decode = (s) => s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, '&');

// Title and authors from the arXiv API. null if the paper does not exist (or arXiv is unreachable).
export async function arxivMeta(id) {
  const r = await fetch('https://export.arxiv.org/api/query?id_list=' + encodeURIComponent(id), {
    headers: { 'User-Agent': 'DeepQ-Verify/1.0 (deep-quantum-science.com)' },
  });
  if (!r.ok) return null;
  const xml = await r.text();
  const entry = xml.split('<entry>')[1];
  if (!entry) return null;
  const title = decode((entry.match(/<title>([\s\S]*?)<\/title>/) || [])[1] || '').replace(/\s+/g, ' ').trim();
  const authors = [...entry.matchAll(/<author>\s*<name>([\s\S]*?)<\/name>/g)].map((m) => decode(m[1]).trim());
  if (!title || title === 'Error' || !authors.length) return null;
  return { title, authors };
}

// "Dr. Maseim Bassis Kenmoe" ~ "M. B. Kenmoe": same last name, same first initial.
export function normName(n) {
  return String(n || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()
    .replace(/\b(dr|prof|professor|mr|mrs|ms|phd|jr|sr)\b\.?/g, ' ').replace(/[^a-z\s-]/g, ' ').replace(/\s+/g, ' ').trim();
}
// Canonical key of an author: "kenmoe m" (last name, first initial), whatever the spelling of the first names.
export function authorKey(n) {
  const w = normName(n).split(' ');
  return w.length < 2 ? normName(n) : `${w[w.length - 1]} ${w[0][0]}`;
}
export function matchAuthor(name, authors) {
  const a = normName(name).split(' ');
  if (a.length < 2) return null;
  for (const au of authors) {
    const b = normName(au).split(' ');
    if (b.length < 2) continue;
    if (a[a.length - 1] === b[b.length - 1] && a[0][0] === b[0][0]) return au;
  }
  return null;
}

export async function underLimit(kv, key, limit, ttl) {
  const n = Number((await kv.get(key)) || 0);
  if (n >= limit) return false;
  await kv.put(key, String(n + 1), { expirationTtl: ttl });
  return true;
}
export const getJob = (kv, id) => kv.get('verify:job:' + id, 'json');
export const putJob = (kv, job) => kv.put('verify:job:' + job.id, JSON.stringify({ ...job, updated_at: new Date().toISOString() }), { expirationTtl: JOB_TTL });

// Free check: one per author (by email and by name), within a monthly total cap.
export async function freeKeys(job) {
  return { e: 'verify:free:e:' + (await sha256('verify:' + job.email)), n: 'verify:free:n:' + (await sha256('verify:' + authorKey(job.author_match))) };
}
export async function freeAvailable(env, kv, job) {
  if (!job.author_match) return false;
  const k = await freeKeys(job);
  if ((await kv.get(k.e)) || (await kv.get(k.n))) return false;
  const used = Number((await kv.get('verify:freecount:' + new Date().toISOString().slice(0, 7))) || 0);
  return used < Number(env.VERIFY_FREE_MONTHLY_CAP || 20);
}
export async function useFree(kv, job) {
  const k = await freeKeys(job);
  const stamp = JSON.stringify({ job: job.id, at: new Date().toISOString() });
  await kv.put(k.e, stamp);
  await kv.put(k.n, stamp);
  const m = 'verify:freecount:' + new Date().toISOString().slice(0, 7);
  await kv.put(m, String(Number((await kv.get(m)) || 0) + 1), { expirationTtl: 40 * 86400 });
}

export const ownerMail = (env, subject, text, attachments) =>
  env.OWNER_EMAIL ? sendEmail(env, { to: env.OWNER_EMAIL, subject, text, html: undefined, attachments, from: verifyFrom(env) }) : Promise.resolve(false);
export const verifyFrom = (env) => env.VERIFY_FROM || 'Deep Quantum Science <verify@deep-quantum-science.com>';

// ------------------------------------------------------------------ texts (EN / DE)
export const T = {
  en: {
    brand: 'Paper verification',
    hello: (n) => `Hello ${n},`,
    confirmSubject: (id) => `Confirm your verification request (arXiv:${id})`,
    confirmIntro: (id, title) => `You asked Deep Quantum Science to check the analytical calculations of arXiv:${id}, “${title}”.`,
    confirmFree: 'As an author of this paper, your first verification is free.',
    confirmPaid: (p) => `This verification costs ${p} €. After confirming, you can pay securely with PayPal.`,
    confirmAction: 'Please confirm your email address:',
    confirmButton: 'Confirm my request',
    confirmIgnore: 'If you did not ask for this, simply ignore this email. Nothing will happen, and your details are deleted after 48 hours.',
    signoff: 'Deep Quantum Science · Regensburg',
    queuedTitle: (n) => `Thank you, ${n}. Your paper is in the queue.`,
    queuedText: (id) => `We are checking arXiv:${id}. You will receive the PDF report by email, usually within two working days.`,
    queuedNote: 'Every report is read by a physicist before it is sent to you.',
    payTitle: (n) => `${n}, one step left: the payment.`,
    payText: (id, p) => `Independent verification of the analytical calculations of arXiv:${id}, with a PDF report: ${p} € (final price; no VAT is charged under § 19 UStG).`,
    payWhy: (reason) => reason,
    whyUsed: 'The free verification for this author has already been used.',
    whyNotAuthor: 'Your name was not found among the authors listed on arXiv, so the free verification does not apply.',
    whyCap: 'This month’s free verifications are all taken.',
    payConsent: 'I accept the <a href="/terms#verification">terms of sale</a> and ask you to start the verification right away. I know that my right of withdrawal ends once the report has been delivered.',
    payConsentErr: 'Please accept the terms first.',
    paidTitle: 'Payment received. Your paper is in the queue.',
    expiredTitle: 'This link is no longer valid.',
    expiredText: 'Confirmation links are valid for 48 hours and can be used once. If you already confirmed, there is nothing more to do.',
    again: 'Send a new request',
    reportSubject: (id) => `Your verification report for arXiv:${id}`,
    reportIntro: (id, title) => `Please find attached the verification report for arXiv:${id}, “${title}”.`,
    reportHow: 'Each statement listed in the report was checked against an independent computation (symbolic algebra, high-precision numerics, CODATA constants), not against the derivation in the paper. Equation numbers refer to the printed version.',
    reportReply: 'Questions or remarks on the report? Simply reply to this email.',
    backToSite: 'Back to the website',
  },
  de: {
    brand: 'Paper-Prüfung',
    hello: (n) => `Guten Tag ${n},`,
    confirmSubject: (id) => `Bitte bestätigen Sie Ihre Prüfanfrage (arXiv:${id})`,
    confirmIntro: (id, title) => `Sie haben Deep Quantum Science gebeten, die analytischen Rechnungen von arXiv:${id} („${title}“) zu prüfen.`,
    confirmFree: 'Als Autor bzw. Autorin dieses Papers ist Ihre erste Prüfung kostenlos.',
    confirmPaid: (p) => `Diese Prüfung kostet ${p} €. Nach der Bestätigung können Sie sicher mit PayPal bezahlen.`,
    confirmAction: 'Bitte bestätigen Sie Ihre E-Mail-Adresse:',
    confirmButton: 'Anfrage bestätigen',
    confirmIgnore: 'Falls Sie das nicht angefragt haben, ignorieren Sie diese E-Mail einfach. Es passiert nichts, und Ihre Daten werden nach 48 Stunden gelöscht.',
    signoff: 'Deep Quantum Science · Regensburg',
    queuedTitle: (n) => `Vielen Dank, ${n}. Ihr Paper ist in der Warteschlange.`,
    queuedText: (id) => `Wir prüfen arXiv:${id}. Sie erhalten den PDF-Bericht per E-Mail, in der Regel innerhalb von zwei Werktagen.`,
    queuedNote: 'Jeder Bericht wird von einem Physiker gelesen, bevor er an Sie geht.',
    payTitle: (n) => `${n}, nur noch ein Schritt: die Zahlung.`,
    payText: (id, p) => `Unabhängige Prüfung der analytischen Rechnungen von arXiv:${id} mit PDF-Bericht: ${p} € (Endpreis; keine Umsatzsteuer gemäß § 19 UStG).`,
    payWhy: (reason) => reason,
    whyUsed: 'Die kostenlose Prüfung für diesen Autor wurde bereits genutzt.',
    whyNotAuthor: 'Ihr Name steht nicht in der Autorenliste auf arXiv, daher gilt die kostenlose Prüfung nicht.',
    whyCap: 'Die kostenlosen Prüfungen dieses Monats sind vergeben.',
    payConsent: 'Ich akzeptiere die <a href="/terms#verification">Verkaufsbedingungen</a> und verlange den sofortigen Beginn der Prüfung. Mir ist bekannt, dass mein Widerrufsrecht mit der Lieferung des Berichts erlischt.',
    payConsentErr: 'Bitte akzeptieren Sie zuerst die Bedingungen.',
    paidTitle: 'Zahlung erhalten. Ihr Paper ist in der Warteschlange.',
    expiredTitle: 'Dieser Link ist nicht mehr gültig.',
    expiredText: 'Bestätigungslinks gelten 48 Stunden und nur einmal. Wenn Sie bereits bestätigt haben, ist nichts weiter zu tun.',
    again: 'Neue Anfrage senden',
    reportSubject: (id) => `Ihr Prüfbericht für arXiv:${id}`,
    reportIntro: (id, title) => `anbei erhalten Sie den Prüfbericht für arXiv:${id} („${title}“). Der Bericht ist auf Englisch.`,
    reportHow: 'Jede im Bericht aufgeführte Aussage wurde mit einer unabhängigen Rechnung geprüft (symbolische Algebra, hochgenaue Numerik, CODATA-Konstanten), nicht anhand der Herleitung im Paper. Gleichungsnummern beziehen sich auf die gedruckte Fassung.',
    reportReply: 'Fragen oder Anmerkungen zum Bericht? Antworten Sie einfach auf diese E-Mail.',
    backToSite: 'Zur Website',
  },
};

const mailShell = (body) => `<!doctype html><html><body style="margin:0;padding:24px;background:#f3f4f8;font:16px/1.6 -apple-system,Segoe UI,Helvetica,Arial,sans-serif;color:#15113a">
<div style="max-width:560px;margin:auto;background:#fff;border-radius:14px;padding:28px 26px">${body}</div></body></html>`;
const btn = (href, label) => `<p><a href="${esc(href)}" style="display:inline-block;padding:12px 22px;border-radius:999px;background:#0a7462;color:#fff;text-decoration:none;font-weight:600">${esc(label)}</a></p>`;

export function confirmEmail(lang, job, url, free, p) {
  const L = T[lang];
  const lines = [L.hello(job.name), '', L.confirmIntro(job.arxiv, job.title), free ? L.confirmFree : L.confirmPaid(p), '', L.confirmAction, url, '', L.confirmIgnore, '', L.signoff];
  const html = mailShell(`<p>${esc(L.hello(job.name))}</p><p>${esc(L.confirmIntro(job.arxiv, job.title))}</p><p>${esc(free ? L.confirmFree : L.confirmPaid(p))}</p>
<p>${esc(L.confirmAction)}</p>${btn(url, L.confirmButton)}<p style="color:#585676;font-size:14px">${esc(L.confirmIgnore)}</p><p style="color:#585676;font-size:14px">${esc(L.signoff)}</p>`);
  return { subject: L.confirmSubject(job.arxiv), text: lines.join('\n'), html };
}

export function reportEmail(lang, job) {
  const L = T[lang];
  const text = [L.hello(job.name), '', L.reportIntro(job.arxiv, job.title), '', L.reportHow, '', L.reportReply, '', L.signoff].join('\n');
  const html = mailShell(`<p>${esc(L.hello(job.name))}</p><p>${esc(L.reportIntro(job.arxiv, job.title))}</p><p>${esc(L.reportHow)}</p><p>${esc(L.reportReply)}</p><p style="color:#585676;font-size:14px">${esc(L.signoff)}</p>`);
  return { subject: L.reportSubject(job.arxiv), text, html };
}

// Report email to the requester, with the PDF attached. Replies go to the owner.
export async function deliver(env, kv, job) {
  const pdf = await kv.get('verify:pdf:' + job.id);
  if (!pdf) return false;
  const mail = reportEmail(job.lang, job);
  const ok = await sendEmail(env, {
    to: job.email, ...mail, from: verifyFrom(env),
    attachments: [{ filename: `Verification_report_arXiv_${job.arxiv.replace('/', '_')}.pdf`, content: pdf }],
  });
  if (ok) await putJob(kv, { ...job, status: 'sent', sent_at: new Date().toISOString() });
  return ok;
}
