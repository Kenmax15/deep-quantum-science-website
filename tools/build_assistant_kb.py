"""Builds the website assistant's knowledge base from the published pages.

    python3 tools/build_assistant_kb.py

Reads the English text of the main pages (the German spans are skipped: the model
answers in the visitor's language anyway) plus the list of blog articles, and writes
functions/_lib/assistant-kb.js. Run it again whenever page content changes, so the
assistant never contradicts the site. Standard library only.
"""
from __future__ import annotations

import html
import json
import pathlib
import re
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
OUT = ROOT / "functions" / "_lib" / "assistant-kb.js"

PAGES = [
    ("index.html", "https://deep-quantum-science.com/", "Homepage: services, approach, process, tools, about, publications, contact"),
    ("manuscript.html", "https://deep-quantum-science.com/manuscript", "DeepQ Manuscript (software)"),
    ("arxiv-digest.html", "https://deep-quantum-science.com/arxiv-digest", "Free arXiv digest (service)"),
    ("verify.html", "https://deep-quantum-science.com/verify", "Paper verification (service)"),
]
SKIP_TAGS = {"script", "style", "nav", "footer", "svg", "canvas", "noscript", "template", "button", "form", "math", "annotation"}
BLOCK = {"p", "li", "h1", "h2", "h3", "h4", "summary", "dt", "dd", "figcaption", "tr", "div", "section", "header", "details"}
VOID = {"br", "img", "input", "meta", "link", "hr", "source", "wbr", "area", "col", "embed", "param", "track"}


class TextOf(HTMLParser):
    """Visible English text, with headings as '##' lines and list items as '- '."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack: list[bool] = []   # True = this element is skipped
        self.out: list[str] = []

    def skipping(self) -> bool:
        return any(self.stack)

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        a = dict(attrs)
        cls = (a.get("class") or "").split()
        skip = (tag in SKIP_TAGS or "de" in cls or "katex-mathml" in cls or "hp" in cls
                or a.get("aria-hidden") == "true" or "hidden" in a or tag == "form")
        self.stack.append(skip)
        if self.skipping():
            return
        if tag in ("h1", "h2", "h3"):
            self.out.append("\n## ")
        elif tag == "li":
            self.out.append("\n- ")
        elif tag in BLOCK:
            self.out.append("\n")
        elif tag == "a" and a.get("href", "").startswith(("http", "/", "mailto:")) and "#" not in a.get("href", "")[:1]:
            pass

    def handle_endtag(self, tag):
        if tag in VOID or not self.stack:
            return
        if not self.skipping() and tag in ("b", "strong", "small", "a", "span", "em", "code"):
            self.out.append(" ")
        self.stack.pop()

    def handle_data(self, data):
        if not self.skipping():
            self.out.append(data)

    def text(self) -> str:
        t = html.unescape("".join(self.out))
        t = re.sub(r"[ \t\r\f\v]+", " ", t)
        t = re.sub(r" *\n *", "\n", t)
        t = re.sub(r"\n(## |- )\n+", r"\n\1", t)
        t = re.sub(r"\n{2,}", "\n", t)
        return t.strip()


def page_text(name: str) -> str:
    raw = (SITE / name).read_text(encoding="utf-8")
    body = raw[raw.index("<body"):]
    p = TextOf()
    p.feed(body)
    return p.text()


def blog_list() -> str:
    raw = (SITE / "blog" / "index.html").read_text(encoding="utf-8")
    items = []
    for href, title in re.findall(r'<a[^>]+href="([^"#]+\.html|[^"#]+/)"[^>]*>\s*(?:<[^>]+>\s*)*([^<]{8,140})', raw):
        if href.startswith(("http", "../", "/")) or "index" in href:
            continue
        slug = href.replace(".html", "")
        items.append(f"- {html.unescape(title).strip()}: https://deep-quantum-science.com/blog/{slug}")
    seen, out = set(), []
    for i in items:
        if i not in seen:
            seen.add(i)
            out.append(i)
    return "\n".join(out)


FACTS = """## Key facts (always correct)
- Company: Deep Quantum Science Consulting, founded by Dr. Maseim Bassis Kenmoe, PhD in theoretical condensed matter physics. Based in Regensburg, Germany; works on site in Bavaria or remotely.
- Contact: email deepqscience@gmail.com, or the contact form at https://deep-quantum-science.com/#kontakt. Replies within two working days. A first conversation about a project is free.
- DeepQ Manuscript: Windows 10/11 (64-bit) software converting Word to LaTeX and LaTeX to Word, locally. Free trial with 5 conversions per direction. Licence 29.99 EUR one-time per user, paid with PayPal on https://deep-quantum-science.com/manuscript; the licence key arrives immediately on the page and by email. Institute or group licences: on request by email.
- Free arXiv digest: sign up on https://deep-quantum-science.com/arxiv-digest. Weekday emails with the new arXiv papers closest to the subscriber's topics, in English, French, German or Spanish. Free. To subscribe you enter your email address and topics on that page and confirm with the link we email you (no account or password). Unsubscribe in one click from any email.
- Paper verification: on https://deep-quantum-science.com/verify an author enters an arXiv identifier, their name as on the paper and their email address. We check the analytical calculations against independent computations and email a PDF report in English (usually within two working days), citing the printed equation numbers. Each author gets one paper verified free; further papers, or requests by non-authors, cost 49 EUR via PayPal. Every report is read by a physicist before it is sent.
- Legal pages: privacy https://deep-quantum-science.com/datenschutz, terms https://deep-quantum-science.com/terms, legal notice https://deep-quantum-science.com/impressum.
- YouTube: https://www.youtube.com/@DeepQuantumScience · LinkedIn: https://www.linkedin.com/in/maseim-bassis-kenmoe-22077"""


def build() -> str:
    parts = [FACTS]
    for name, url, label in PAGES:
        parts.append(f"# {label}\nURL: {url}\n{page_text(name)}")
    parts.append("# Blog articles\n" + blog_list())
    return "\n\n".join(parts)


if __name__ == "__main__":
    kb = build()
    OUT.write_text(
        "// Generated by tools/build_assistant_kb.py from the published pages. Do not edit by hand.\n"
        f"export const KB = {json.dumps(kb, ensure_ascii=False)};\n",
        encoding="utf-8",
    )
    print(f"wrote {OUT.relative_to(ROOT)}: {len(kb)} characters, about {len(kb) // 4} tokens")
