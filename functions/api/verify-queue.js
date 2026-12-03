// /api/verify-queue — used only by the GitHub workflow, with the secret VERIFY_QUEUE_TOKEN.
//   GET                                      → {jobs: [{id, arxiv}]} queued jobs, oldest first (no personal data)
//   POST {id, action: 'start'}               → job is running
//   POST {id, action: 'done', pdf, headline} → report stored; the owner gets it to review and release
//   POST {id, action: 'failed', reason}      → back to the owner
import { deliver, getJob, json, ownerMail, putJob, siteUrl, token } from '../_lib/verify.js';

function same(a, b) {
  if (!a || !b || a.length !== b.length) return false;
  let r = 0;
  for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return r === 0;
}
const authorized = (request, env) => {
  const auth = (request.headers.get('Authorization') || '').replace(/^Bearer\s+/i, '');
  return env.VERIFY_QUEUE_TOKEN && env.VERIFY_QUEUE_TOKEN.length >= 32 && same(auth, env.VERIFY_QUEUE_TOKEN);
};

export async function onRequestGet({ request, env }) {
  if (!authorized(request, env)) return json({ error: 'unauthorized' }, 401);
  const kv = env.ORDERS;
  const jobs = [];
  let cursor;
  do {
    const pg = await kv.list({ prefix: 'verify:job:', cursor });
    for (const k of pg.keys) {
      const j = await kv.get(k.name, 'json');
      // a job "running" for more than 6 h is considered lost and offered again
      const stale = j?.status === 'running' && Date.now() - Date.parse(j.started_at || 0) > 6 * 3600e3;
      if (j && (j.status === 'queued' || stale)) jobs.push({ id: j.id, arxiv: j.arxiv, queued_at: j.queued_at });
    }
    cursor = pg.list_complete ? undefined : pg.cursor;
  } while (cursor);
  jobs.sort((a, b) => String(a.queued_at).localeCompare(String(b.queued_at)));
  return json({ jobs: jobs.map(({ id, arxiv }) => ({ id, arxiv })) });
}

export async function onRequestPost({ request, env }) {
  if (!authorized(request, env)) return json({ error: 'unauthorized' }, 401);
  let d = {};
  try { d = await request.json(); } catch {}
  const kv = env.ORDERS;
  const job = /^[a-f0-9]{20}$/.test(String(d.id)) ? await getJob(kv, d.id) : null;
  if (!job) return json({ error: 'unknown job' }, 404);
  const now = new Date().toISOString();

  if (d.action === 'start') {
    await putJob(kv, { ...job, status: 'running', started_at: now, attempts: (job.attempts || 0) + 1 });
    return json({ ok: true });
  }
  if (d.action === 'failed') {
    await putJob(kv, { ...job, status: 'failed', failed_at: now, fail_reason: String(d.reason || '').slice(0, 500) });
    await ownerMail(env, `Verification FAILED: arXiv:${job.arxiv}`,
      `The automatic verification of arXiv:${job.arxiv} failed.\nReason: ${String(d.reason || 'unknown').slice(0, 500)}\n\nRequester: ${job.name} <${job.email}> (${job.free ? 'free' : 'paid'}).\nPlease check the GitHub workflow log, then re-queue or reply to the requester.`);
    return json({ ok: true });
  }
  if (d.action === 'done') {
    const pdf = String(d.pdf || '');
    if (!/^[A-Za-z0-9+/=]{1000,}$/.test(pdf) || pdf.length > 20e6) return json({ error: 'bad pdf' }, 400);
    await kv.put('verify:pdf:' + job.id, pdf, { expirationTtl: 60 * 86400 });
    const headline = String(d.headline || '').slice(0, 300);
    const done = { ...job, status: 'review', done_at: now, headline };
    await putJob(kv, done);
    if (env.VERIFY_AUTO_RELEASE === '1') {
      await deliver(env, kv, done);
      return json({ ok: true, released: true });
    }
    const t = token();
    await kv.put('verify:release:' + t, job.id, { expirationTtl: 60 * 86400 });
    const link = `${siteUrl(env, request)}/api/verify-release?t=${t}`;
    await ownerMail(env, `To review: verification of arXiv:${job.arxiv}`,
      `The report for arXiv:${job.arxiv} is ready (attached).\n“${job.title}”\nHeadline: ${headline}\n\nRequester: ${job.name} <${job.email}>, ${job.free ? 'free (author)' : 'paid'}, language ${job.lang}.\n\nIf the report is right, send it to the requester with this link:\n${link}\n\nIf not, do not click: reply to the requester yourself, or re-run the workflow.`,
      [{ filename: `Verification_report_arXiv_${job.arxiv.replace('/', '_')}.pdf`, content: pdf }]);
    return json({ ok: true, released: false });
  }
  return json({ error: 'bad action' }, 400);
}

export async function onRequest() {
  return json({ error: 'method_not_allowed' }, 405);
}
