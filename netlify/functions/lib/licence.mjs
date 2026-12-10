// Creates licence keys exactly like the owner's issue_license.py scripts:
//   DQM1. (DeepQ Manuscript) or DQP1. (Paper2Talk)<base64url(payload)>.<base64url(RSA PKCS#1 v1.5 SHA-256 signature)>
// Each product's private key comes from its own secret (see products.mjs), holding
// the full contents of that product's private_key.json. It is never sent to the browser.
import { createHash, randomBytes } from 'node:crypto';
import { PRODUCTS } from './products.mjs';

const SHA256_PREFIX = Buffer.from('3031300d060960864801650304020105000420', 'hex');

// json.dumps(obj, sort_keys=True, separators=(',',':')) with Python's default ensure_ascii=True
export function pyJson(obj) {
  const esc = (s) => JSON.stringify(s).replace(/[\u007f-￿]/g, (c) => {
    const code = c.charCodeAt(0);
    return code === 0x7f ? c : '\\u' + code.toString(16).padStart(4, '0');
  });
  const keys = Object.keys(obj).sort();
  return '{' + keys.map((k) => esc(k) + ':' + esc(String(obj[k]))).join(',') + '}';
}

// datetime.now(timezone.utc).isoformat()
export function pyIsoNow(date = new Date()) {
  const p = (n, l = 2) => String(n).padStart(l, '0');
  return `${date.getUTCFullYear()}-${p(date.getUTCMonth() + 1)}-${p(date.getUTCDate())}T` +
    `${p(date.getUTCHours())}:${p(date.getUTCMinutes())}:${p(date.getUTCSeconds())}` +
    (date.getUTCMilliseconds() ? `.${p(date.getUTCMilliseconds(), 3)}000` : '') + '+00:00';
}

const b64url = (buf) => Buffer.from(buf).toString('base64').replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');

function modPow(base, exp, mod) {
  let result = 1n; base %= mod;
  while (exp > 0n) {
    if (exp & 1n) result = (result * base) % mod;
    base = (base * base) % mod;
    exp >>= 1n;
  }
  return result;
}

export function signPayload(payload, privateKey) {
  const n = BigInt('0x' + privateKey.n), d = BigInt('0x' + privateKey.d);
  const size = Math.ceil(n.toString(2).length / 8);
  const digest = Buffer.concat([SHA256_PREFIX, createHash('sha256').update(payload).digest()]);
  const em = Buffer.concat([Buffer.from([0x00, 0x01]), Buffer.alloc(size - digest.length - 3, 0xff), Buffer.from([0x00]), digest]);
  const sig = modPow(BigInt('0x' + em.toString('hex')), d, n).toString(16).padStart(size * 2, '0');
  return Buffer.from(sig, 'hex');
}

export function issueLicence(privateKey, customer, { licenseId, issuedAt, product = PRODUCTS.manuscript } = {}) {
  customer = String(customer || '').trim();
  if (customer.length < 1 || customer.length > 200) throw new Error('Customer name must be 1 to 200 characters.');
  // Guard against a swapped secret. Only Paper2Talk key files are known to carry product: "paper2talk",
  // so the check never depends on what the older DeepQ Manuscript key file contains.
  if (privateKey.product && (privateKey.product === 'paper2talk') !== (product.licenceProduct === 'paper2talk'))
    throw new Error(`${product.secret} holds the key of "${privateKey.product}", not of ${product.name}.`);
  const payload = Buffer.from(pyJson({
    product: product.licenceProduct, edition: 'full', key_id: privateKey.key_id,
    license_id: licenseId || randomBytes(16).toString('hex'), customer,
    issued_at: issuedAt || pyIsoNow(),
  }), 'utf8');
  return product.prefix + b64url(payload) + '.' + b64url(signPayload(payload, privateKey));
}

// Reads a product's private key from its secret. Tolerates a byte-order mark, surrounding
// whitespace and a value that was pasted as a quoted JSON string.
export function loadPrivateKey(product = PRODUCTS.manuscript) {
  const name = product.secret;
  let raw = process.env[name];
  if (!raw) throw new Error(name + ' is not configured.');
  raw = String(raw).replace(/^\uFEFF/, '').trim();
  let key;
  try { key = JSON.parse(raw); if (typeof key === 'string') key = JSON.parse(key.trim()); }
  catch { throw new Error(name + ' is not valid JSON (it must be the full contents of private_key.json, starting with {).'); }
  if (!key || typeof key !== 'object') throw new Error(name + ' is not a JSON object (it must be the full contents of private_key.json, starting with {).');
  const missing = ['n', 'd', 'key_id'].filter((f) => !key[f]);
  if (missing.length) {
    const hint = missing.includes('d') && key.n ? ' This looks like the PUBLIC key file; paste private_key.json instead.' : '';
    throw new Error(`${name} is incomplete: missing ${missing.join(', ')} (fields found: ${Object.keys(key).join(', ') || 'none'}).${hint}`);
  }
  return key;
}

// Owner check without a payment: signs a test key and verifies the signature with the public half.
// Returns only yes/no, the field names and a reason; never any part of the key.
export function checkPrivateKey(product = PRODUCTS.manuscript) {
  try {
    const key = loadPrivateKey(product);
    const lic = issueLicence(key, 'Key check', { product });
    const [, body, sig] = lic.split('.');
    const unb = (t) => Buffer.from(t.replace(/-/g, '+').replace(/_/g, '/'), 'base64');
    const n = BigInt('0x' + key.n), e = BigInt(key.e || 65537);
    const size = Math.ceil(n.toString(2).length / 8);
    const back = modPow(BigInt('0x' + unb(sig).toString('hex')), e, n).toString(16).padStart(size * 2, '0');
    const digest = createHash('sha256').update(unb(body)).digest('hex');
    if (!back.endsWith(digest)) return { ok: false, problem: 'The key signs, but the signature does not verify: n and d do not belong together.' };
    return { ok: true, keyId: key.key_id };
  } catch (err) {
    return { ok: false, problem: err.message };
  }
}
