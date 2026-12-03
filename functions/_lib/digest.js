// Shared code for the free arXiv digest (Cloudflare Pages Functions).
//
// Storage: the KV namespace bound as ORDERS, under the prefix "digest:".
//   digest:pending:<token>  profile waiting for email confirmation (expires after 48 h)
//   digest:sub:<id>         confirmed subscriber; <id> = SHA-256 of the lower-case email
//   digest:rl:*             rate-limit counters (salted IP hash, expire after 1 h / 1 day)
// Emails go out through Resend (RESEND_API_KEY), like the contact form and the licences.
// Everything the subscriber reads (confirmation email, confirmation page, unsubscribe page)
// is written to them directly, in the language they chose for their digest. English is the default.

export const LANGS = ['en', 'fr', 'de', 'es'];
export const pickLang = (l) => (LANGS.includes(String(l || '').slice(0, 2)) ? String(l).slice(0, 2) : 'en');

export const EMAIL_RE = /^[^\s@<>()[\]\\,;:"]+@[^\s@<>()[\]\\,;:"]+\.[^\s@<>()[\]\\,;:"]{2,}$/;
export const CAT_RE = /^[a-z-]+(\.[A-Za-z-]+)?$/;
export const ARXIV_ID_RE = /^(\d{4}\.\d{4,5}|[a-z-]+(\.[A-Z]{2})?\/\d{7})(v\d+)?$/;
export const LIMITS = { name: 80, topics: 6, topic: 200, categories: 12, seeds: 5, perHour: 5, confirmationsPerDay: 40 };

export const esc = (s) =>
  String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
export const json = (body, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });

export async function sha256(text) {
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('');
}
export function token() {
  const a = new Uint8Array(24);
  crypto.getRandomValues(a);
  return [...a].map((b) => b.toString(16).padStart(2, '0')).join('');
}
export const subscriberId = (email) => sha256('digest:' + email.trim().toLowerCase());
export const siteUrl = (env, request) => (env.SITE_URL || new URL(request.url).origin).replace(/\/$/, '');

// ---------------------------------------------------------------- texts
// {name} is the subscriber's name; every text also has a form without a name.
export const T = {
  en: {
    confirmSubject: 'Confirm your arXiv digest',
    hello: (n) => (n ? `Hello ${n},` : 'Hello,'),
    confirmIntro: 'You asked to receive a free daily arXiv digest from Deep Quantum Science, chosen for your research topics.',
    confirmAction: 'Please confirm your email address to start:',
    confirmButton: 'Confirm my subscription',
    confirmIgnore: 'If you did not ask for this, simply ignore this email: nothing will be sent to you, and your details are deleted after 48 hours.',
    yourTopics: 'Your topics',
    signoff: 'Deep Quantum Science · Regensburg',
    okTitle: (n) => (n ? `Welcome, ${n}. Your digest is on its way.` : 'Welcome. Your digest is on its way.'),
    okText: (e) => `Your subscription is confirmed. From the next weekday morning, ${e} will receive the new arXiv papers closest to your research.`,
    okNote: 'On days without a closely matching paper, we tell you so in one line instead of filling the list. Every email has a link to unsubscribe.',
    expiredTitle: 'This confirmation link is no longer valid.',
    expiredText: 'Links are valid for 48 hours and can be used once. If you already confirmed, there is nothing more to do. Otherwise, please sign up again.',
    signUpAgain: 'Sign up again',
    unsubAsk: (n) => (n ? `${n}, do you want to stop your arXiv digest?` : 'Do you want to stop your arXiv digest?'),
    unsubAskText: 'You will no longer receive any email from this service, and your details will be deleted.',
    unsubButton: 'Unsubscribe',
    unsubDone: (n) => (n ? `Done, ${n}. You are unsubscribed.` : 'Done. You are unsubscribed.'),
    unsubDoneText: 'Your details have been deleted. You will not receive any more digests. You can sign up again at any time.',
    unsubGone: 'This subscription no longer exists.',
    unsubGoneText: 'You are not subscribed with this link, so there is nothing to do.',
    backToSite: 'Back to the website',
    ack: 'Thank you to arXiv for use of its open access interoperability.',
  },
  fr: {
    confirmSubject: 'Confirmez votre veille arXiv',
    hello: (n) => (n ? `Bonjour ${n},` : 'Bonjour,'),
    confirmIntro: 'Vous avez demandé à recevoir la veille arXiv gratuite de Deep Quantum Science, choisie pour vos thèmes de recherche.',
    confirmAction: 'Merci de confirmer votre adresse e-mail pour commencer :',
    confirmButton: 'Confirmer mon inscription',
    confirmIgnore: "Si vous n'êtes pas à l'origine de cette demande, ignorez simplement cet e-mail : vous ne recevrez rien, et vos données seront effacées après 48 heures.",
    yourTopics: 'Vos thèmes',
    signoff: 'Deep Quantum Science · Regensburg',
    okTitle: (n) => (n ? `Bienvenue, ${n}. Votre veille est en route.` : 'Bienvenue. Votre veille est en route.'),
    okText: (e) => `Votre inscription est confirmée. Dès le prochain matin de semaine, ${e} recevra les nouveaux articles arXiv les plus proches de vos recherches.`,
    okNote: "Les jours sans article vraiment proche, nous vous le disons en une ligne au lieu de remplir la liste. Chaque e-mail contient un lien de désabonnement.",
    expiredTitle: "Ce lien de confirmation n'est plus valable.",
    expiredText: "Les liens sont valables 48 heures et ne servent qu'une fois. Si vous avez déjà confirmé, vous n'avez rien d'autre à faire. Sinon, inscrivez-vous à nouveau.",
    signUpAgain: "S'inscrire à nouveau",
    unsubAsk: (n) => (n ? `${n}, voulez-vous arrêter votre veille arXiv ?` : 'Voulez-vous arrêter votre veille arXiv ?'),
    unsubAskText: 'Vous ne recevrez plus aucun e-mail de ce service, et vos données seront effacées.',
    unsubButton: 'Me désabonner',
    unsubDone: (n) => (n ? `C'est fait, ${n} : votre abonnement est arrêté.` : "C'est fait : votre abonnement est arrêté."),
    unsubDoneText: 'Vos données ont été effacées. Vous ne recevrez plus de veille. Vous pouvez vous réinscrire à tout moment.',
    unsubGone: "Cet abonnement n'existe plus.",
    unsubGoneText: "Aucun abonnement ne correspond à ce lien : il n'y a rien à faire.",
    backToSite: 'Retour au site',
    ack: "Merci à arXiv pour l'utilisation de son interopérabilité en libre accès.",
  },
  de: {
    confirmSubject: 'Bitte bestätigen Sie Ihren arXiv-Überblick',
    hello: (n) => (n ? `Guten Tag ${n},` : 'Guten Tag,'),
    confirmIntro: 'Sie haben den kostenlosen täglichen arXiv-Überblick von Deep Quantum Science angefordert, ausgewählt nach Ihren Forschungsthemen.',
    confirmAction: 'Bitte bestätigen Sie Ihre E-Mail-Adresse, um zu starten:',
    confirmButton: 'Anmeldung bestätigen',
    confirmIgnore: 'Falls Sie das nicht angefordert haben, ignorieren Sie diese E-Mail einfach: Sie erhalten nichts, und Ihre Angaben werden nach 48 Stunden gelöscht.',
    yourTopics: 'Ihre Themen',
    signoff: 'Deep Quantum Science · Regensburg',
    okTitle: (n) => (n ? `Willkommen, ${n}. Ihr Überblick ist unterwegs.` : 'Willkommen. Ihr Überblick ist unterwegs.'),
    okText: (e) => `Ihre Anmeldung ist bestätigt. Ab dem nächsten Werktagmorgen erhält ${e} die neuen arXiv-Paper, die Ihrer Forschung am nächsten sind.`,
    okNote: 'An Tagen ohne wirklich passendes Paper sagen wir Ihnen das in einer Zeile, statt die Liste aufzufüllen. Jede E-Mail enthält einen Abmeldelink.',
    expiredTitle: 'Dieser Bestätigungslink ist nicht mehr gültig.',
    expiredText: 'Links gelten 48 Stunden und nur einmal. Wenn Sie bereits bestätigt haben, ist nichts weiter zu tun. Andernfalls melden Sie sich bitte erneut an.',
    signUpAgain: 'Erneut anmelden',
    unsubAsk: (n) => (n ? `${n}, möchten Sie Ihren arXiv-Überblick beenden?` : 'Möchten Sie Ihren arXiv-Überblick beenden?'),
    unsubAskText: 'Sie erhalten dann keine E-Mails dieses Dienstes mehr, und Ihre Angaben werden gelöscht.',
    unsubButton: 'Abmelden',
    unsubDone: (n) => (n ? `Erledigt, ${n}. Sie sind abgemeldet.` : 'Erledigt. Sie sind abgemeldet.'),
    unsubDoneText: 'Ihre Angaben wurden gelöscht. Sie erhalten keinen Überblick mehr. Sie können sich jederzeit wieder anmelden.',
    unsubGone: 'Dieses Abonnement besteht nicht mehr.',
    unsubGoneText: 'Zu diesem Link gibt es kein Abonnement, es ist also nichts zu tun.',
    backToSite: 'Zurück zur Website',
    ack: 'Vielen Dank an arXiv für die Nutzung seiner Open-Access-Schnittstellen.',
  },
  es: {
    confirmSubject: 'Confirme su resumen de arXiv',
    hello: (n) => (n ? `Hola, ${n}:` : 'Hola:'),
    confirmIntro: 'Ha solicitado recibir el resumen diario gratuito de arXiv de Deep Quantum Science, elegido según sus temas de investigación.',
    confirmAction: 'Confirme su dirección de correo electrónico para empezar:',
    confirmButton: 'Confirmar mi suscripción',
    confirmIgnore: 'Si no lo ha solicitado usted, ignore este correo: no recibirá nada y sus datos se borrarán al cabo de 48 horas.',
    yourTopics: 'Sus temas',
    signoff: 'Deep Quantum Science · Regensburg',
    okTitle: (n) => (n ? `Le damos la bienvenida, ${n}. Su resumen está en camino.` : 'Le damos la bienvenida. Su resumen está en camino.'),
    okText: (e) => `Su suscripción está confirmada. A partir de la próxima mañana laborable, ${e} recibirá los nuevos artículos de arXiv más cercanos a su investigación.`,
    okNote: 'Los días sin ningún artículo realmente cercano, se lo diremos en una línea en lugar de rellenar la lista. Cada correo incluye un enlace para darse de baja.',
    expiredTitle: 'Este enlace de confirmación ya no es válido.',
    expiredText: 'Los enlaces son válidos durante 48 horas y solo una vez. Si ya confirmó, no tiene que hacer nada más. Si no, suscríbase de nuevo.',
    signUpAgain: 'Suscribirse de nuevo',
    unsubAsk: (n) => (n ? `${n}, ¿desea dejar de recibir su resumen de arXiv?` : '¿Desea dejar de recibir su resumen de arXiv?'),
    unsubAskText: 'No recibirá más correos de este servicio y sus datos se borrarán.',
    unsubButton: 'Darme de baja',
    unsubDone: (n) => (n ? `Hecho, ${n}. Se ha dado de baja.` : 'Hecho. Se ha dado de baja.'),
    unsubDoneText: 'Sus datos se han borrado. No recibirá más resúmenes. Puede volver a suscribirse cuando quiera.',
    unsubGone: 'Esta suscripción ya no existe.',
    unsubGoneText: 'No hay ninguna suscripción con este enlace, así que no hay nada que hacer.',
    backToSite: 'Volver al sitio web',
    ack: 'Gracias a arXiv por el uso de su interoperabilidad de acceso abierto.',
  },
};

// ---------------------------------------------------------------- pages
// A small standalone page in the colours and fonts of the website, in the subscriber's language.
export function page(lang, { title, text = '', note = '', button = null, form = null, home, brand = 'arXiv digest', extra = '' }, status = 200) {
  const L = T[lang] || T.en;
  const action = form
    ? `<form method="post" action="${esc(form.action)}"><button class="btn" type="submit">${esc(form.label)}</button></form>`
    : button ? `<a class="btn" href="${esc(button.href)}">${esc(button.label)}</a>` : '';
  const html = `<!doctype html>
<html lang="${lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex"><title>${esc(title)} · Deep Quantum Science</title>
<link rel="icon" href="/favicon.ico" sizes="48x48">
<style>
@font-face{font-family:"Alegreya";src:url("/assets/fonts/alegreya.woff2") format("woff2");font-weight:500 600;font-display:swap}
@font-face{font-family:"IBM Plex Sans";src:url("/assets/fonts/plex-sans.woff2") format("woff2");font-weight:400 600;font-display:swap}
:root{color-scheme:dark;--night:#0b0724;--panel:#150e3b;--rule:#2a2360;--text:#ecf5f3;--muted:#aaa6cc;--mint:#92ffd8;--ink:#062a24}
@media (prefers-color-scheme: light){:root{color-scheme:light;--night:#eceff7;--panel:#fff;--rule:#d8dbeb;--text:#15113a;--muted:#585676;--mint:#0a7462;--ink:#fff}}
*{box-sizing:border-box}body{margin:0;min-height:100vh;display:grid;place-items:center;padding:32px 18px;background:var(--night);color:var(--text);font:400 17px/1.6 "IBM Plex Sans","Segoe UI",system-ui,sans-serif}
main{max-width:620px;width:100%;background:var(--panel);border:1px solid var(--rule);border-radius:18px;padding:36px 32px}
.brand{display:flex;align-items:center;gap:10px;font:600 13px/1 "IBM Plex Sans",sans-serif;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);margin-bottom:26px}
.brand img{width:26px;height:auto}
h1{font:600 clamp(26px,4vw,34px)/1.2 Alegreya,Georgia,serif;margin:0 0 14px}
p{margin:0 0 14px;color:var(--text)}.note{color:var(--muted);font-size:15px}
.btn{display:inline-block;margin:10px 0 4px;padding:12px 22px;border:0;border-radius:999px;background:var(--mint);color:var(--ink);font:600 16px "IBM Plex Sans",sans-serif;text-decoration:none;cursor:pointer}
.home{display:inline-block;margin-top:18px;color:var(--muted);font-size:14px}.ack{margin-top:26px;font-size:12.5px;color:var(--muted)}
</style></head><body><main>
<div class="brand"><img src="/assets/logo-nav.webp" alt="" width="26" height="28">Deep Quantum Science · ${esc(brand)}</div>
<h1>${esc(title)}</h1>
${text ? `<p>${esc(text)}</p>` : ''}${note ? `<p class="note">${esc(note)}</p>` : ''}${action}${extra}
<p><a class="home" href="${esc(home)}">${esc(L.backToSite)}</a></p>
<p class="ack">${esc(L.ack)}</p>
</main></body></html>`;
  return new Response(html, {
    status,
    headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex', 'Referrer-Policy': 'no-referrer' },
  });
}

// ---------------------------------------------------------------- confirmation email
export function confirmationEmail(lang, sub, confirmUrl) {
  const L = T[lang] || T.en;
  const topics = sub.themes.map((t) => `<li>${esc(t)}</li>`).join('');
  const html = `<!doctype html><html lang="${lang}"><body style="margin:0;background:#f6f7fb">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center" style="padding:24px 12px">
<table role="presentation" width="560" cellpadding="0" cellspacing="0" style="max-width:560px;width:100%;background:#fff;border-radius:10px">
<tr><td style="padding:20px 28px;background:#0e082c;border-radius:10px 10px 0 0;font:600 13px Arial,sans-serif;letter-spacing:.08em;color:#92ffd8">DEEP QUANTUM SCIENCE · ARXIV</td></tr>
<tr><td style="padding:24px 28px;font:15px/1.6 Arial,sans-serif;color:#15113a">
<p style="margin:0 0 12px">${esc(L.hello(sub.name))}</p>
<p style="margin:0 0 12px">${esc(L.confirmIntro)}</p>
<p style="margin:0 0 18px">${esc(L.confirmAction)}</p>
<p style="margin:0 0 22px"><a href="${esc(confirmUrl)}" style="display:inline-block;padding:12px 22px;border-radius:999px;background:#0c7d69;color:#fff;font:600 15px Arial,sans-serif;text-decoration:none">${esc(L.confirmButton)}</a></p>
<p style="margin:0 0 6px;font-weight:600">${esc(L.yourTopics)}</p><ul style="margin:0 0 18px;padding-left:20px">${topics}</ul>
<p style="margin:0 0 12px;color:#585676;font-size:13.5px">${esc(L.confirmIgnore)}</p>
<p style="margin:18px 0 0;color:#585676;font-size:13px">${esc(L.signoff)}</p></td></tr></table></td></tr></table></body></html>`;
  const text = `${L.hello(sub.name)}\n\n${L.confirmIntro}\n${L.confirmAction}\n${confirmUrl}\n\n${L.yourTopics}:\n` +
    sub.themes.map((t) => `- ${t}`).join('\n') + `\n\n${L.confirmIgnore}\n\n${L.signoff}\n`;
  return { subject: L.confirmSubject, html, text };
}

export async function sendEmail(env, { to, subject, html, text, headers, from, attachments }) {
  const res = await fetch(env.RESEND_API_URL || 'https://api.resend.com/emails', {
    method: 'POST',
    headers: { Authorization: 'Bearer ' + env.RESEND_API_KEY, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      from: from || env.DIGEST_FROM || 'Deep Quantum Science arXiv digest <digest@deep-quantum-science.com>',
      reply_to: env.OWNER_EMAIL || undefined,
      to: [to], subject, html, text, headers, attachments,
    }),
  });
  return res.ok;
}

// Counter in KV with expiry; returns false when the limit is reached.
export async function underLimit(kv, key, limit, ttl) {
  const n = Number((await kv.get(key)) || 0);
  if (n >= limit) return false;
  await kv.put(key, String(n + 1), { expirationTtl: ttl });
  return true;
}
