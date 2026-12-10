// GET /api/config[?product=paper2talk] -> public checkout settings (the PayPal Client ID is public by design).
// Add &check=1 to also test the product's private key: keyOk/keyProblem say whether it is complete
// and signs correctly. No part of the key is ever returned. (Signing costs CPU, so only on request.)
import { productOf } from './lib/products.mjs';
import { checkPrivateKey } from './lib/licence.mjs';
export default async (req) => {
  const params = req ? new URL(req.url).searchParams : new URLSearchParams();
  const product = productOf(params.get('product'));
  const clientId = process.env.PAYPAL_CLIENT_ID;
  const ready = Boolean(clientId && process.env.PAYPAL_CLIENT_SECRET && process.env[product.secret]);
  return Response.json({ ready, clientId: ready ? clientId : null, sandbox: process.env.PAYPAL_ENV !== 'live',
    product: product.id, price: product.price, ...(params.has('check') ? keyStatus(product) : {}) },
    { headers: { 'Cache-Control': 'no-store' } });
};
function keyStatus(product) {
  const c = checkPrivateKey(product);
  return c.ok ? { keyOk: true, keyId: c.keyId } : { keyOk: false, keyProblem: c.problem };
}
export const config = { path: '/api/config' };
