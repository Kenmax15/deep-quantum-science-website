// GET /api/verify-confirm?t=<token> — link in the confirmation email of /verify.
// Free check available → the job is queued. Otherwise → payment page (PayPal).
import { page } from '../_lib/digest.js';
import { T, esc, freeAvailable, getJob, ownerMail, price, putJob, siteUrl, useFree } from '../_lib/verify.js';

export async function onRequestGet({ request, env }) {
  const url = new URL(request.url);
  const t = (url.searchParams.get('t') || '').replace(/[^a-f0-9]/g, '').slice(0, 64);
  const home = siteUrl(env, request);
  const kv = env.ORDERS;
  const id = t && kv ? await kv.get('verify:confirm:' + t) : null;
  const job = id ? await getJob(kv, id) : null;
  if (!job) {
    const lang = (request.headers.get('Accept-Language') || '').startsWith('de') ? 'de' : 'en';
    const L = T[lang];
    return page(lang, { title: L.expiredTitle, text: L.expiredText, button: { href: home + '/verify', label: L.again }, home, brand: L.brand }, 410);
  }
  const L = T[job.lang];
  if (job.status === 'pending_email') {
    job.email_confirmed_at = new Date().toISOString();
    if (await freeAvailable(env, kv, job)) {
      await useFree(kv, job);
      Object.assign(job, { status: 'queued', free: true, queued_at: new Date().toISOString() });
      await putJob(kv, job);
      await kv.delete('verify:confirm:' + t);
      await ownerMail(env, `Verification queued (free): arXiv:${job.arxiv}`,
        `${job.name} <${job.email}> — author on arXiv as "${job.author_match}".\n${job.title}\nhttps://arxiv.org/abs/${job.arxiv}\n${job.note ? '\nNote: ' + job.note + '\n' : ''}\nThe GitHub workflow will pick it up within the hour.`);
    } else {
      job.status = 'payment_required';
      job.why = !job.author_match ? 'not_author' : 'used_or_cap';
      await putJob(kv, job);
    }
  }
  if (job.status === 'payment_required') return payPage(env, job, home);
  return page(job.lang, { title: L.queuedTitle(job.name), text: L.queuedText(job.arxiv), note: L.queuedNote, home, brand: L.brand });
}

function payPage(env, job, home) {
  const L = T[job.lang];
  const p = price(env);
  const why = job.why === 'not_author' ? L.whyNotAuthor : L.whyUsed;
  const extra = `
<style>.pc{display:flex;gap:10px;align-items:flex-start;margin:18px 0 12px;font-size:15px}.pc input{margin-top:5px;width:18px;height:18px}
#pp{margin-top:14px;background:#fff;border-radius:12px;padding:12px}#pp[hidden]{display:none}.msg{font-size:15px;margin-top:10px;color:var(--mint)}</style>
<div class="pc"><input type="checkbox" id="ok"><label for="ok">${L.payConsent}</label></div>
<div id="pp" hidden></div><p class="msg" id="msg" role="status"></p>
<script src="https://www.paypal.com/sdk/js?client-id=${encodeURIComponent(env.PAYPAL_CLIENT_ID || '')}&currency=EUR&intent=capture&components=buttons&locale=${job.lang === 'de' ? 'de_DE' : 'en_GB'}"></script>
<script>
(function(){
  const J=${JSON.stringify({ j: job.id, k: job.pay_key })}, ok=document.getElementById('ok'), pp=document.getElementById('pp'), msg=document.getElementById('msg');
  const post=(b)=>fetch('/api/verify-pay',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(Object.assign({},J,b))}).then(r=>r.json());
  ok.addEventListener('change',()=>{pp.hidden=!ok.checked;msg.textContent='';});
  if(!window.paypal){msg.textContent='PayPal could not be loaded. Please write to deepqscience@gmail.com.';return;}
  window.paypal.Buttons({style:{layout:'vertical',label:'pay',shape:'rect'},
    onClick:(d,a)=>{if(!ok.checked){msg.textContent=${JSON.stringify(L.payConsentErr)};return a.reject();}return a.resolve();},
    createOrder:()=>post({action:'create',consent:true}).then(d=>{if(!d.id)throw new Error(d.error||'error');return d.id;}),
    onApprove:(d)=>post({action:'capture',orderID:d.orderID}).then(r=>{
      if(r.ok){document.querySelector('h1').textContent=${JSON.stringify(L.paidTitle)};document.querySelectorAll('main>p:not(:last-child):not(.ack), .pc, #pp').forEach(e=>e.remove());msg.textContent=${JSON.stringify(L.queuedText(job.arxiv) + ' ' + L.queuedNote)};}
      else msg.textContent=r.error||'The payment could not be completed. You have not been charged.';}),
    onError:()=>{msg.textContent='The payment could not be completed. You have not been charged.';}
  }).render('#pp');
})();
</script>`;
  return page(job.lang, { title: L.payTitle(job.name), text: L.payText(job.arxiv, p.value.replace('.', job.lang === 'de' ? ',' : '.')), note: why, home, brand: L.brand, extra });
}

export async function onRequest() {
  return new Response('Method not allowed', { status: 405 });
}
