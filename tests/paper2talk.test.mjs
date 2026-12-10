// Offline test of the Paper2Talk checkout (PayPal and Resend simulated).
// Run: P2T_TEST_KEY=/path/to/throwaway/private_key.json node tests/paper2talk.test.mjs
// Prints the key it issued, so the Python app can verify it with the matching throwaway public key.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import { useMemoryStore } from '../netlify/functions/lib/store.mjs';

const keyFile = process.env.P2T_TEST_KEY;
if (!keyFile) { console.log('P2T_TEST_KEY not set: Paper2Talk checkout test skipped.'); process.exit(0); }
const priv = fs.readFileSync(keyFile, 'utf8');
const manuscriptPriv = fs.readFileSync(new URL('./test_private.json', import.meta.url), 'utf8');
Object.assign(process.env, { PAYPAL_CLIENT_ID: 'test-id', PAYPAL_CLIENT_SECRET: 'test-secret', PAYPAL_ENV: 'sandbox',
  P2T_LICENSE_PRIVATE_KEY: priv, LICENSE_PRIVATE_KEY: manuscriptPriv, RESEND_API_KEY: 're_test', OWNER_EMAIL: 'owner@example.com',
  MAIL_FROM: 'DeepQ Manuscript <licence@deep-quantum-science.com>' });
useMemoryStore();

let mails = [], orderBodies = [];
globalThis.fetch = async (url, opts = {}) => {
  const j = (d, s = 200) => new Response(JSON.stringify(d), { status: s, headers: { 'Content-Type': 'application/json' } });
  if (url.endsWith('/v1/oauth2/token')) return j({ access_token: 'tok' });
  if (url.endsWith('/v2/checkout/orders') && opts.method === 'POST') { orderBodies.push(JSON.parse(opts.body)); return j({ id: 'ORDER' + Math.floor(Math.random() * 1e9) }, 201); }
  if (url.includes('/capture')) return j({ status: 'COMPLETED', payment_source: { paypal: { email_address: 'lab@example.com', name: { given_name: 'Ada', surname: 'Lovelace' } } },
      purchase_units: [{ payments: { captures: [{ id: 'CAPP2T000042', status: 'COMPLETED', amount: { currency_code: 'EUR', value: '29.99' } }] } }] }, 201);
  if (url === 'https://api.resend.com/emails') { mails.push(JSON.parse(opts.body)); return j({ id: 'mail' }); }
  throw new Error('unexpected fetch ' + url);
};

const { default: create } = await import('../netlify/functions/create-order.mjs');
const { default: capture } = await import('../netlify/functions/capture-order.mjs');
const { default: cfg } = await import('../netlify/functions/config.mjs');
const call = async (fn, body) => { const r = await fn(new Request('https://x/api', { method: 'POST', body: JSON.stringify(body) })); return { status: r.status, data: await r.json() }; };

const c = await (await cfg(new Request('https://x/api/config?product=paper2talk'))).json();
assert.equal(c.ready, true); assert.equal(c.product, 'paper2talk');
assert.equal((await call(create, { name: 'Lab X', consent: true, product: 'nonsense' })).status, 400);

const o = await call(create, { name: 'Quantum Lab Regensburg', consent: true, product: 'paper2talk' });
assert.equal(o.status, 200);
assert.equal(orderBodies.at(-1).purchase_units[0].items[0].name, 'Paper2Talk licence');
const r = await call(capture, { orderID: o.data.id });
assert.equal(r.status, 200, JSON.stringify(r.data));
assert.ok(r.data.key.startsWith('DQP1.'));
const payload = JSON.parse(Buffer.from(r.data.key.split('.')[1].replace(/-/g, '+').replace(/_/g, '/'), 'base64').toString());
assert.equal(payload.product, 'paper2talk'); assert.equal(payload.customer, 'Quantum Lab Regensburg');
const buyer = mails[0];
assert.equal(buyer.subject, 'Your Paper2Talk licence key');
assert.equal(buyer.from, 'Paper2Talk <licence@deep-quantum-science.com>');
assert.ok(buyer.text.includes(r.data.key) && buyer.text.includes('P2T-') && !buyer.text.includes('Manuscript'));
assert.match(mails[1].subject, /^New sale: Paper2Talk \(P2T-/);

// Swapped secrets are refused (the buyer is told the key comes by email, the owner gets ACTION NEEDED).
process.env.P2T_LICENSE_PRIVATE_KEY = manuscriptPriv; process.env.LICENSE_PRIVATE_KEY = priv;
const o2 = await call(create, { name: 'Swap Test', consent: true });   // Manuscript order, Paper2Talk key in its secret
const r2 = await call(capture, { orderID: o2.data.id });
assert.equal(r2.status, 500); assert.match(mails.at(-1).subject, /ACTION NEEDED: paid DeepQ Manuscript order/);
console.log('All Paper2Talk checkout tests passed.');
console.log('KEY=' + r.data.key);
