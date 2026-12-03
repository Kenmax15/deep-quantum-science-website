"""Talks to /api/verify-queue for the paper-verification workflow.

    python verification/queue.py next              → prints "<job id> <arXiv id>" of the oldest queued job, or nothing
    python verification/queue.py start  <job>
    python verification/queue.py done   <job> <report.pdf> <headline.txt>
    python verification/queue.py failed <job> "<reason>"

Needs SITE_URL and VERIFY_QUEUE_TOKEN. Prints no personal data (the queue holds none).
"""
import base64
import json
import os
import pathlib
import sys
import urllib.request

SITE = os.environ.get("SITE_URL", "https://deep-quantum-science.com").rstrip("/")
TOKEN = os.environ["VERIFY_QUEUE_TOKEN"]
UA = "DeepQ-Verify/1.0 (+https://deep-quantum-science.com/verify)"   # Cloudflare blocks the default Python UA


def call(method, body=None):
    req = urllib.request.Request(SITE + "/api/verify-queue", method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json", "User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())


def main(argv):
    cmd = argv[1]
    if cmd == "next":
        jobs = call("GET")["jobs"]
        if jobs:
            print(jobs[0]["id"], jobs[0]["arxiv"])
    elif cmd == "start":
        call("POST", {"id": argv[2], "action": "start"})
    elif cmd == "done":
        pdf = base64.b64encode(pathlib.Path(argv[3]).read_bytes()).decode()
        headline = pathlib.Path(argv[4]).read_text(encoding="utf-8").strip() if pathlib.Path(argv[4]).exists() else ""
        print(call("POST", {"id": argv[2], "action": "done", "pdf": pdf, "headline": headline[:300]}))
    elif cmd == "failed":
        call("POST", {"id": argv[2], "action": "failed", "reason": argv[3][:500]})
    else:
        sys.exit("unknown command")


if __name__ == "__main__":
    main(sys.argv)
