"""Daily sending job of the free arXiv digest (run by .github/workflows/arxiv-digest.yml).

    python -m veille.send            # from the digest/ folder

1. Downloads the confirmed subscribers from the website (/api/digest-subscribers, secret token).
2. Downloads today's arXiv announcements once for all their categories, encodes them once.
3. For each subscriber: ranks, writes the email in their language, sends it through Resend
   with a one-click unsubscribe link (List-Unsubscribe header, RFC 8058).

The repository is public, so the workflow logs are too: this script never prints an
email address, a name or a topic, only counts and the first characters of the subscriber id.

Environment:
  SITE_URL               https://deep-quantum-science.com
  DIGEST_EXPORT_TOKEN    same secret as in the Cloudflare project
  RESEND_API_KEY         Resend key (sending access)
  DIGEST_FROM            optional sender, default "Deep Quantum Science arXiv digest <digest@deep-quantum-science.com>"
  DIGEST_MAX_EMAILS      optional cap per run (default 90: Resend's free plan allows 100 emails a day,
                         shared with licence emails)
  DRY_RUN=1              build everything, send nothing
  ONLY_ID=<prefix>       send only to the subscriber whose id starts with this (for tests)
  RESEND_API_URL         optional, for tests with a fake Resend server
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.request

from .arxiv_source import fetch_papers_by_id, fetch_todays_papers
from .email_render import render
from .explain import explain
from .i18n import lang_of
from .ranker import Ranker

SITE = os.environ.get("SITE_URL", "https://deep-quantum-science.com").rstrip("/")
FROM = os.environ.get("DIGEST_FROM", "Deep Quantum Science arXiv digest <digest@deep-quantum-science.com>")
RESEND_URL = os.environ.get("RESEND_API_URL", "https://api.resend.com/emails")
DRY = os.environ.get("DRY_RUN", "") not in ("", "0", "false")
MAX_EMAILS = int(os.environ.get("DIGEST_MAX_EMAILS", "90"))
ONLY = os.environ.get("ONLY_ID", "").strip()
UA = "DeepQ-Digest/1.0 (+https://deep-quantum-science.com/arxiv-digest)"


def http_json(url: str, data: dict | None = None, headers: dict | None = None) -> tuple[int, dict]:
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(url, data=body, method="POST" if data is not None else "GET",
                                 headers={"User-Agent": UA, "Content-Type": "application/json", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, {"error": e.read()[:200].decode(errors="replace")}


def load_subscribers() -> list[dict]:
    status, data = http_json(f"{SITE}/api/digest-subscribers",
                             headers={"Authorization": "Bearer " + os.environ["DIGEST_EXPORT_TOKEN"]})
    if status != 200:
        sys.exit(f"Could not load subscribers (HTTP {status}).")
    subs = data.get("subscribers", [])
    if ONLY:
        subs = [s for s in subs if s["id"].startswith(ONLY)]
    return subs


def send(sub: dict, subject: str, html: str, text: str, unsub_url: str) -> bool:
    payload = {"from": FROM, "to": [sub["email"]], "subject": subject, "html": html, "text": text,
               "headers": {"List-Unsubscribe": f"<{unsub_url}>", "List-Unsubscribe-Post": "List-Unsubscribe=One-Click"}}
    for attempt in range(3):
        status, _ = http_json(RESEND_URL, payload, {"Authorization": "Bearer " + os.environ["RESEND_API_KEY"]})
        if status in (200, 201):
            return True
        if status == 429:          # Resend allows a few requests per second: wait and retry
            time.sleep(2 + 2 * attempt)
            continue
        print(f"  send failed: HTTP {status}")
        return False
    return False


def main() -> None:
    subs = load_subscribers()
    print(f"{len(subs)} confirmed subscriber(s){' (dry run)' if DRY else ''}")
    if not subs:
        return
    cats = sorted({c for s in subs for c in s.get("categories", [])})
    papers = fetch_todays_papers(cats)
    print(f"{len(papers)} new arXiv papers today in {len(cats)} categories")
    if not papers:
        print("No arXiv announcement today (weekend or holiday): nothing to send.")
        return

    ranker = Ranker()
    vecs = ranker.encode_papers(papers)
    today = dt.date.today()
    sent = failed = 0
    for s in subs[:MAX_EMAILS]:
        idx = [i for i, p in enumerate(papers) if set(p.categories) & set(s.get("categories", []))]
        pool = [papers[i] for i in idx]
        seeds = fetch_papers_by_id(s.get("seed_arxiv_ids", []))
        matches = ranker.rank(pool, vecs[idx], s, seeds, top_k=8) if pool else []
        lang = lang_of(s)
        notes = explain(matches, s, lang)
        unsub = f"{SITE}/api/digest-unsubscribe?id={s['id']}&t={s['unsub']}&lang={lang}"
        subject, html, text = render(s, matches, notes, today, manage_url=f"{SITE}/arxiv-digest", unsub_url=unsub)
        ok = True if DRY else send(s, subject, html, text, unsub)
        sent += ok
        failed += not ok
        print(f"  {s['id'][:8]} [{lang}] {len(matches)} paper(s) -> {'built' if DRY else 'sent' if ok else 'FAILED'}")
        if not DRY:
            time.sleep(0.6)
    skipped = max(0, len(subs) - MAX_EMAILS)
    print(f"Done: {sent} {'built' if DRY else 'sent'}, {failed} failed, {skipped} over the daily cap.")
    if skipped:
        print("Daily cap reached: raise DIGEST_MAX_EMAILS after upgrading the Resend plan.")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
