// The products sold on the site. Each one has its own licence key pair:
// the private key (full contents of its private_key.json) is a secret of the site, named by `secret`.
export const PRODUCTS = {
  manuscript: {
    id: 'manuscript',
    name: 'DeepQ Manuscript',
    licenceProduct: 'deepq-manuscript',   // "product" field inside the key
    prefix: 'DQM1.',
    secret: 'LICENSE_PRIVATE_KEY',
    price: { value: '29.99', currency_code: 'EUR' },
    priceText: '29,99 EUR',
    receipt: 'DQM',
    item: 'DeepQ Manuscript licence',
    itemLong: 'DeepQ Manuscript licence (1 user, perpetual)',
    download: 'https://deep-quantum-science.com/manuscript.html#trial',
    activate: ['Open DeepQ Manuscript.', 'Click "Enter licence key".', 'Paste the complete key and click "Activate". No internet connection is needed.'],
    activateHtml: 'open DeepQ Manuscript, click <i>Enter licence key</i>, paste the complete key and click <i>Activate</i>. No internet connection is needed.',
  },
  paper2talk: {
    id: 'paper2talk',
    name: 'Paper2Talk',
    licenceProduct: 'paper2talk',
    prefix: 'DQP1.',
    secret: 'P2T_LICENSE_PRIVATE_KEY',
    price: { value: '29.99', currency_code: 'EUR' },
    priceText: '29,99 EUR',
    receipt: 'P2T',
    item: 'Paper2Talk licence',
    itemLong: 'Paper2Talk licence (1 user, perpetual)',
    download: 'https://deep-quantum-science.com/paper2talk#download',
    activate: ['Open Paper2Talk.', 'Click "Licence" in the top band.', 'Paste the complete key and click "Activate". No internet connection is needed.'],
    activateHtml: 'open Paper2Talk, click <i>Licence</i> in the top band, paste the complete key and click <i>Activate</i>. No internet connection is needed.',
  },
};

// Unknown or missing ids fall back to DeepQ Manuscript, so the existing Manuscript page keeps working unchanged.
export function productOf(id) {
  return PRODUCTS[id] || PRODUCTS.manuscript;
}
export const isProduct = (id) => Object.prototype.hasOwnProperty.call(PRODUCTS, id);
