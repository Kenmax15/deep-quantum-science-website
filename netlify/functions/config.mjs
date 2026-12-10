// GET /api/config[?product=paper2talk] -> public checkout settings (the PayPal Client ID is public by design).
import { productOf } from './lib/products.mjs';
export default async (req) => {
  const product = productOf(req ? new URL(req.url).searchParams.get('product') : null);
  const clientId = process.env.PAYPAL_CLIENT_ID;
  const ready = Boolean(clientId && process.env.PAYPAL_CLIENT_SECRET && process.env[product.secret]);
  return Response.json({ ready, clientId: ready ? clientId : null, sandbox: process.env.PAYPAL_ENV !== 'live',
    product: product.id, price: product.price },
    { headers: { 'Cache-Control': 'no-store' } });
};
export const config = { path: '/api/config' };
