// Sends emails through the Resend HTTP API.
export async function sendMail({ to, subject, text, html, replyTo, fromName }) {
  const key = process.env.RESEND_API_KEY;
  if (!key) throw new Error('RESEND_API_KEY is not configured.');
  // MAIL_FROM may set the sending address; the display name follows the product sold.
  const env = (process.env.MAIL_FROM || '').trim();
  const addr = (env.match(/<([^>]+)>/) || [])[1] || (env.includes('@') ? env : 'licence@deep-quantum-science.com');
  const from = fromName ? `${fromName} <${addr}>` : (env || `DeepQ Manuscript <${addr}>`);
  const res = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      from,
      to: Array.isArray(to) ? to : [to], subject, text, html,
      reply_to: replyTo || process.env.OWNER_EMAIL || undefined,
    }),
  });
  if (!res.ok) throw new Error('Email could not be sent (' + res.status + '): ' + (await res.text()).slice(0, 200));
  return res.json();
}

import { PRODUCTS } from './products.mjs';

const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

// Licence email with a simplified invoice (Kleinbetragsrechnung, § 33 UStDV).
export function licenceEmail({ name, key, date, receipt, captureId, product = PRODUCTS.manuscript }) {
  const P = product;
  const seller = 'Dr. Maseim Bassis Kenmoe · Deep Quantum Science Consulting · Prüfeninger Str. 121 · 93049 Regensburg · Germany';
  const text = `Thank you for buying ${P.name}.

Your licence key (licensed to: ${name}):

${key}

How to activate:
${P.activate.map((s, i) => `${i + 1}. ${s}`).join('\n')}

Download: ${P.download}

RECEIPT ${receipt}
Date: ${date}
1 × ${P.itemLong} — ${P.priceText}
Total paid: ${P.priceText} via PayPal (transaction ${captureId})
Gemäß § 19 UStG wird keine Umsatzsteuer berechnet. / No VAT is charged under § 19 UStG (small business).

Seller: ${seller}
Terms of sale: https://deep-quantum-science.com/terms.html

Questions? Just reply to this email.
`;
  const html = `<div style="font-family:Segoe UI,Arial,sans-serif;color:#15113a;max-width:600px;line-height:1.55">
<h2 style="margin:0 0 12px">Thank you for buying ${esc(P.name)}</h2>
<p>Your licence key, licensed to <b>${esc(name)}</b>:</p>
<pre style="white-space:pre-wrap;word-break:break-all;background:#f1f4fa;border:1px solid #d8dbeb;border-radius:8px;padding:12px;font-size:12px">${esc(key)}</pre>
<p><b>How to activate:</b> ${P.activateHtml}</p>
<p><a href="${P.download}">Download ${esc(P.name)}</a></p>
<hr style="border:0;border-top:1px solid #d8dbeb;margin:20px 0">
<p style="font-size:13px"><b>Receipt ${esc(receipt)}</b> · ${esc(date)}<br>
1 × ${esc(P.itemLong)} — ${P.priceText}<br>
Total paid: ${P.priceText} via PayPal (transaction ${esc(captureId)})<br>
Gemäß § 19 UStG wird keine Umsatzsteuer berechnet. / No VAT is charged under § 19 UStG (small business).</p>
<p style="font-size:12px;color:#585676">Seller: ${esc(seller)}<br><a href="https://deep-quantum-science.com/terms.html">Terms of sale</a> · Questions? Just reply to this email.</p></div>`;
  return { subject: `Your ${P.name} licence key`, text, html, fromName: P.name };
}
