# Deep Quantum Science website

Website of Deep Quantum Science Consulting (https://deep-quantum-science.com) with automatic
licence sales for **DeepQ Manuscript** (29,99 €, PayPal).

## Structure

| Path | What it is |
|---|---|
| `site/` | The published website (HTML, fonts, images). No build step. |
| `netlify/functions/` | Serverless checkout: `config`, `create-order`, `capture-order`. |
| `netlify/functions/lib/licence.mjs` | Creates `DQM1.` licence keys exactly like `issue_license.py` (RSA-3072, SHA-256). |
| `tests/` | Offline test of the checkout with a **throwaway test key** (not the real licence key). Run `npm test`. |

## Maintaining the site

| Tool | What it does |
|---|---|
| `tools/build_blog.py` | Generates the blog pages, feed and article list. |
| `tools/build_legal.py` | Generates the legal pages (privacy, terms, legal notice) and the 404 page, in English and German. |
| `tools/site_polish.py` | Final pass over every page; run it after any change. It handles clean URLs, meta and social tags, favicons, the consent script, WOFF2/WebP, lazy-loading, image sizes, footer links, `sitemap.xml` and `robots.txt`. It is idempotent. |
| `tools/check_links.py` | Crawls a local copy of the site and reports broken links, missing anchors, images without alt text and pages without a description (`--external` also checks outside links; DOIs are verified with the DOI registry). |

Local preview with Cloudflare's own server (clean URLs, `_headers`, functions):
`npx wrangler pages dev site --port 8788`.

### Contact form

`functions/api/contact.js` receives the homepage form. It checks every field again on the server and blocks spam in four ways:

- a hidden honeypot field;
- a minimum of 3 s on the page;
- a limit on the number of links;
- at most 5 messages per hour per visitor (salted IP hash in KV, kept for 1 hour).

It then emails the message to `OWNER_EMAIL` via Resend, with reply-to set to the sender. Two variables are optional: `CONTACT_FROM` (sender) and `RATE_SALT`.

### Consent and audience measurement

`site/assets/consent.js` shows the consent banner on every page. Cloudflare Web Analytics (cookieless) is loaded **only after consent**, and the footer link "Cookie settings" reopens the choice.

In the Cloudflare dashboard, the project's automatic Web Analytics injection must stay **off** (Workers & Pages → project → Metrics/Settings → Web Analytics). Otherwise the beacon would load without consent.

## Free arXiv digest

`/arxiv-digest` lets researchers sign up for a free email, on weekdays, with the new arXiv papers
closest to their topics, in English (default), French, German or Spanish. No AI API is used:
papers are ranked with the open `bge-base-en-v1.5` embedding model.

| Path | What it is |
|---|---|
| `tools/build_digest_page.py` | Generates `site/arxiv-digest.html` from the homepage's styles. |
| `functions/api/digest-subscribe.js` | Sign-up: checks, anti-spam (honeypot, timing, 5 per hour per visitor, 40 confirmations per day), sends the confirmation link (double opt-in). |
| `functions/api/digest-confirm.js` | Confirmation link: stores the subscriber, answers with a page addressed to them in their language. |
| `functions/api/digest-unsubscribe.js` | Unsubscribe link (GET asks, POST deletes; supports one-click unsubscribe in mail apps). |
| `functions/api/digest-subscribers.js` | Subscriber list for the sending job, only with `DIGEST_EXPORT_TOKEN`. |
| `functions/_lib/digest.js` | Shared texts (4 languages), pages and confirmation email. |
| `digest/veille/` | Ranking and email engine (Python). `send.py` is the daily job. |
| `.github/workflows/arxiv-digest.yml` | Runs `send.py` Monday to Friday at 05:20 UTC; can be started by hand (dry run by default). |

Subscribers are stored in the `ORDERS` KV namespace under `digest:`. The repository is public, so the
job's logs never show addresses or topics.

Secrets to add before going live:

| Where | Name | Value |
|---|---|---|
| Cloudflare project (Production) | `DIGEST_EXPORT_TOKEN` | a random string of at least 32 characters |
| GitHub → Settings → Secrets → Actions | `DIGEST_EXPORT_TOKEN` | the same string |
| GitHub → Settings → Secrets → Actions | `RESEND_API_KEY` | the Resend key already used by the site |

Optional Cloudflare variables: `DIGEST_FROM` (sender), `DIGEST_CONFIRMATIONS_PER_DAY` (default 40).
Resend's free plan sends 100 emails a day in total (licences included), so the job stops at 90 digests
(`DIGEST_MAX_EMAILS`); upgrade Resend before the list grows past that.

## Website assistant

The "Ask us" button (`site/assets/assistant.js`, loaded on the homepage, the manuscript page and the
arXiv digest page) opens a chat answered by `functions/api/assistant.js` with Cloudflare Workers AI
(`@cf/google/gemma-4-26b-a4b-it`, binding `AI` in `wrangler.toml`), inside the free daily allocation.

- It answers only from `functions/_lib/assistant-kb.js`, generated from the pages by
  `python3 tools/build_assistant_kb.py`. **Run it again after changing page content.**
- Nothing is stored on the server; the conversation stays in the visitor's tab (session storage).
- Limits: 20 questions per hour per visitor, `ASSISTANT_DAILY_CAP` per day in total (default 150),
  then a pause message pointing to the contact form.
- It never sends anything itself: for contact requests it shows a pre-filled form that the visitor
  sends through `/api/contact`, with the usual checks.
- Privacy policy: section 10.

## How a sale works

1. The buyer enters the licence name, accepts the terms and clicks **Continue to payment**; only then is PayPal loaded.
2. `create-order` creates a PayPal order for exactly 29.99 EUR.
3. After payment, `capture-order` captures it, checks amount and currency, creates the licence key,
   shows it on the page, emails it with a receipt (§ 19 UStG) via Resend, and notifies the owner.
   Orders are stored in Netlify Blobs (store `orders`). Calling it twice never charges twice.

## Environment variables (Netlify → Project configuration → Environment variables)

| Name | Value | Secret? |
|---|---|---|
| `PAYPAL_ENV` | `sandbox` for testing, `live` for real sales | no |
| `PAYPAL_CLIENT_ID` | from developer.paypal.com → Apps & Credentials | no |
| `PAYPAL_CLIENT_SECRET` | from the same PayPal app | **yes** |
| `LICENSE_PRIVATE_KEY` | the complete contents of `private_key.json` | **yes** |
| `RESEND_API_KEY` | Resend → API keys (sending access, domain deep-quantum-science.com) | **yes** |
| `MAIL_FROM` | `DeepQ Manuscript <licence@deep-quantum-science.com>` | no |
| `OWNER_EMAIL` | where sale notifications go, also the reply-to address | no |

Never commit `private_key.json` or any secret to this repository.

## Hosting on Cloudflare Pages

The same site and checkout also run on Cloudflare Pages (free, unlimited deploys):

- Build output directory: `site` (no build command). `wrangler.toml` sets `nodejs_compat`.
- `functions/api/*.js` wrap the checkout handlers above; Cloudflare passes the project's
  variables and secrets (same names as in the table) into them.
- Orders are stored in a KV namespace bound as `ORDERS` instead of Netlify Blobs.
- Headers come from `site/_headers`.
