// /api/verify-release?t=<token> — the owner's link to send a reviewed report to the requester.
// GET only shows a button (mail scanners open links); POST sends the email.
import { page } from '../_lib/digest.js';
import { deliver, getJob, siteUrl } from '../_lib/verify.js';

async function load(request, env) {
  const t = (new URL(request.url).searchParams.get('t') || '').replace(/[^a-f0-9]/g, '').slice(0, 64);
  const id = t && env.ORDERS ? await env.ORDERS.get('verify:release:' + t) : null;
  return { t, job: id ? await getJob(env.ORDERS, id) : null };
}

export async function onRequestGet({ request, env }) {
  const home = siteUrl(env, request);
  const { t, job } = await load(request, env);
  if (!job) return page('en', { title: 'This link is no longer valid.', home, brand: 'Paper verification' }, 410);
  if (job.status === 'sent') return page('en', { title: 'Already sent.', text: `The report for arXiv:${job.arxiv} was sent to ${job.email} on ${job.sent_at.slice(0, 10)}.`, home, brand: 'Paper verification' });
  return page('en', {
    title: `Send the report for arXiv:${job.arxiv}?`,
    text: `It will be emailed to ${job.name} <${job.email}>, with the PDF attached and a short ${job.lang === 'de' ? 'German' : 'English'} cover note.`,
    note: job.headline || '', form: { action: `/api/verify-release?t=${t}`, label: 'Send the report' }, home, brand: 'Paper verification',
  });
}

export async function onRequestPost({ request, env }) {
  const home = siteUrl(env, request);
  const { job } = await load(request, env);
  if (!job) return page('en', { title: 'This link is no longer valid.', home, brand: 'Paper verification' }, 410);
  if (job.status === 'sent') return page('en', { title: 'Already sent.', home, brand: 'Paper verification' });
  const ok = await deliver(env, env.ORDERS, job);
  return page('en', ok
    ? { title: 'Sent.', text: `The report is on its way to ${job.email}.`, home, brand: 'Paper verification' }
    : { title: 'Sending failed.', text: 'Resend did not accept the email. Please try again in a few minutes.', home, brand: 'Paper verification' }, ok ? 200 : 502);
}

export async function onRequest() {
  return new Response('Method not allowed', { status: 405 });
}
