// POST /api/verify-pay {j, k, action: 'create' | 'capture', orderID?} — PayPal payment of a verification.
// j = job id, k = the job's secret pay key (only in the confirmation page of that job).
import { createOrder, captureOrder, getOrder, paidCapture } from '../../netlify/functions/lib/paypal.mjs';
import { getJob, json, ownerMail, price, putJob } from '../_lib/verify.js';

export async function onRequestPost({ request, env }) {
  for (const [k, v] of Object.entries(env)) if (typeof v === 'string') process.env[k] = v;
  let d = {};
  try { d = await request.json(); } catch {}
  const kv = env.ORDERS;
  const job = kv && /^[a-f0-9]{20}$/.test(String(d.j)) ? await getJob(kv, d.j) : null;
  if (!job || !d.k || d.k !== job.pay_key) return json({ ok: false, error: 'This request is unknown. Please start again.' }, 404);
  if (job.status !== 'payment_required') return json({ ok: job.status !== 'pending_email', error: job.status === 'pending_email' ? 'Please confirm your email first.' : undefined });
  const p = price(env);

  if (d.action === 'create') {
    if (d.consent !== true) return json({ ok: false, error: 'consent' }, 400);
    const r = await createOrder({
      price: p, customId: job.id, name: 'Paper verification', detail: `Verification report, arXiv:${job.arxiv}`.slice(0, 120),
      description: `Deep Quantum Science paper verification (arXiv:${job.arxiv})`.slice(0, 120),
    });
    if (!r.ok || !r.data.id) return json({ ok: false, error: 'PayPal is not available right now. Please try again in a few minutes.' }, 502);
    await putJob(kv, { ...job, order_id: r.data.id, pay_consent_at: new Date().toISOString() });
    return json({ id: r.data.id });
  }

  if (d.action === 'capture') {
    const id = String(d.orderID || '');
    if (!/^[A-Z0-9]{5,40}$/.test(id) || id !== job.order_id) return json({ ok: false, error: 'Invalid order.' }, 400);
    let r = await captureOrder(id);
    if (!r.ok && r.data?.details?.[0]?.issue === 'ORDER_ALREADY_CAPTURED') r = await getOrder(id);
    const cap = r.ok ? paidCapture(r.data, p) : null;
    if (!cap) return json({ ok: false, error: 'The payment could not be completed. You have not been charged.' }, 402);
    const now = new Date().toISOString();
    await putJob(kv, { ...job, status: 'queued', free: false, paid_at: now, queued_at: now, capture_id: cap.id, amount: cap.amount });
    await ownerMail(env, `Verification queued (paid ${cap.amount.value} €): arXiv:${job.arxiv}`,
      `${job.name} <${job.email}>${job.author_match ? ` — author on arXiv as "${job.author_match}"` : ' — not found among the arXiv authors'}.\n${job.title}\nhttps://arxiv.org/abs/${job.arxiv}\nPayPal order ${id}, transaction ${cap.id}.\n${job.note ? '\nNote: ' + job.note + '\n' : ''}`);
    return json({ ok: true });
  }
  return json({ ok: false, error: 'bad_request' }, 400);
}

export async function onRequest() {
  return json({ ok: false, error: 'method_not_allowed' }, 405);
}
