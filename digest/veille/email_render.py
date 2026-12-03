"""Mise en forme de l'e-mail quotidien, adressé directement à l'abonné, dans sa langue."""
from __future__ import annotations

import datetime as dt
from html import escape

from .i18n import lang_of, t
from .ranker import Match


def _subject(template: str, name: str, n: int) -> str:
    """Les objets commencent par « {name}, » : sans nom, on retire ce préfixe."""
    if not name:
        template = template.replace("{name}, ", "")
        template = template[0].upper() + template[1:]
    return template.format(name=name, n=n)


def render(subscriber: dict, matches: list[Match], notes: list[dict], day: dt.date,
           manage_url: str = "#", unsub_url: str = "#") -> tuple[str, str, str]:
    lang = lang_of(subscriber)
    L = t(lang)
    name = subscriber.get("name", "").strip()
    n = len(matches)
    date = day.strftime(L["date_fmt"])
    form = "subject_none" if n == 0 else "subject_one" if n == 1 else "subject_other"
    subject = _subject(L[form], name, n)
    hello = L["hello"].format(name=name) if name else L["hello_anon"]

    colon = " :" if lang == "fr" else ":"   # typographie française
    cards_html, cards_txt = [], []
    for i, (m, note) in enumerate(zip(matches, notes), 1):
        p = m.paper
        authors = ", ".join(p.authors[:3]) + (f" {L['et_al']}" if len(p.authors) > 3 else "")
        cards_html.append(f"""
<tr><td style="padding:18px 0;border-top:1px solid #e6e8ef">
  <div style="font:600 16px/1.35 Georgia,serif;color:#141a33">
    <a href="{p.url}" style="color:#141a33;text-decoration:none">{i}. {escape(p.title)}</a></div>
  <div style="font:13px/1.5 Arial,sans-serif;color:#6a7086;margin:4px 0 8px">{escape(authors)} · arXiv:{p.arxiv_id}</div>
  <div style="font:14px/1.55 Arial,sans-serif;color:#2b3040">{escape(note['summary'])}</div>
  <div style="font:14px/1.55 Arial,sans-serif;color:#2b3040;margin-top:8px;padding:8px 12px;background:#f3f1ff;border-left:3px solid #6b5bd2">
    <b>{L['why']}{colon}</b> {escape(note['why'])}</div>
  <div style="margin-top:8px"><a href="{p.url}" style="font:600 13px Arial,sans-serif;color:#5444c4">{L['read']} →</a></div>
</td></tr>""")
        cards_txt.append(f"{i}. {p.title}\n   {authors} · {p.url}\n   {note['summary']}\n"
                         f"   {L['why']}{colon} {note['why']}\n")

    intro = L["none"] if n == 0 else L["intro_one"] if n == 1 else L["intro_other"].format(n=n)
    body = "".join(cards_html)
    html = f"""<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(subject)}</title></head>
<body style="margin:0;background:#f6f7fb">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f6f7fb"><tr><td align="center" style="padding:24px 12px">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="max-width:600px;width:100%;background:#fff;border-radius:10px">
<tr><td style="padding:22px 28px;background:#141a33;border-radius:10px 10px 0 0">
  <div style="font:600 13px Arial,sans-serif;letter-spacing:.08em;color:#b9b2ff">DEEP QUANTUM SCIENCE</div>
  <div style="font:600 22px Georgia,serif;color:#fff;margin-top:4px">{escape(L['header'])} · {escape(date)}</div></td></tr>
<tr><td style="padding:22px 28px 6px">
  <div style="font:15px/1.55 Arial,sans-serif;color:#2b3040;margin-bottom:14px">{escape(hello)}<br>{escape(intro)}</div>
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0">{body}</table>
  <div style="font:15px/1.55 Arial,sans-serif;color:#2b3040;padding:18px 0 8px;border-top:1px solid #e6e8ef">{L['signoff']}</div></td></tr>
<tr><td style="padding:16px 28px 24px;font:12px/1.6 Arial,sans-serif;color:#8a8fa3;border-top:1px solid #e6e8ef">
  <a href="{manage_url}" style="color:#5444c4">{L['manage']}</a> · <a href="{unsub_url}" style="color:#8a8fa3">{L['unsub']}</a><br>{L['ack']}</td></tr>
</table></td></tr></table></body></html>"""
    text = (f"{hello}\n{intro}\n\n" + "\n".join(cards_txt) +
            f"\n{L['signoff'].replace('<br>', chr(10))}\n\n{L['manage']}{colon} {manage_url}\n"
            f"{L['unsub']}{colon} {unsub_url}\n{L['ack']}\n")
    return subject, html, text
