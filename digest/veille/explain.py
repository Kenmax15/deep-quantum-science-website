"""Résumé + « Pourquoi cela vous concerne », écrits pour l'abonné, dans sa langue.

Avec ANTHROPIC_API_KEY (sur VOTRE serveur, jamais chez l'utilisateur) : un seul
appel par abonné et par jour. Claude écrit le résumé et l'explication dans la
langue choisie, en s'adressant directement à l'abonné.
Sans clé : repli gratuit (début du résumé en anglais + explication modèle traduite).
"""
from __future__ import annotations

import json
import os
import re

from .i18n import t
from .ranker import Match

LLM_MODEL = os.environ.get("VEILLE_LLM_MODEL", "claude-haiku-5-5")


def _first_sentences(text: str, n: int = 2, max_chars: int = 320) -> str:
    parts = re.split(r"(?<=[.!?])\s+", text)
    out = " ".join(parts[:n])
    return out if len(out) <= max_chars else out[:max_chars].rsplit(" ", 1)[0] + "…"


def _theme_label(m: Match, profile: dict) -> str:
    """Le thème dans la langue de l'abonné si on l'a (themes_display), sinon tel quel."""
    themes, shown = profile.get("themes", []), profile.get("themes_display", [])
    if m.matched_item in themes and len(shown) == len(themes):
        return shown[themes.index(m.matched_item)]
    return m.matched_item


def fallback(matches: list[Match], profile: dict, lang: str) -> list[dict]:
    L = t(lang)
    res = []
    for m in matches:
        if m.matched_kind == "seed":
            why = L["fallback_seed"].format(title=m.matched_item)
        else:
            why = L["fallback_theme"].format(theme=_theme_label(m, profile))
        if m.keyword_hits:
            why += " " + L["fallback_kw"].format(kw=m.keyword_hits[0])
        res.append({"summary": _first_sentences(m.paper.abstract), "why": why})
    return res


def with_llm(matches: list[Match], profile: dict, lang: str) -> list[dict]:
    import anthropic

    L = t(lang)
    client = anthropic.Anthropic()
    items = "\n\n".join(
        f"[{i}] {m.paper.title}\nAbstract: {m.paper.abstract}\n"
        f"(Matched the reader's {'own paper' if m.matched_kind == 'seed' else 'interest'}: {m.matched_item})"
        for i, m in enumerate(matches)
    )
    prompt = (
        f"You write a personal daily arXiv digest for one researcher"
        f"{' named ' + profile['name'] if profile.get('name') else ''}.\n"
        f"Their research interests: {json.dumps(profile.get('themes', []), ensure_ascii=False)}\n\n"
        f"Papers selected for them today:\n{items}\n\n"
        f"For each paper write, in {L['language_name']}:\n"
        "- \"summary\": 1-2 sentences in plain words on what the paper does (no LaTeX, no $ signs);\n"
        "- \"why\": one sentence telling the reader concretely why it is relevant to THEIR work "
        "(a method they could reuse, a related result, competition, a possible collaboration).\n"
        f"{L['llm_style']} Never invent results that are not in the abstract.\n"
        'Return only JSON: [{"i": 0, "summary": "...", "why": "..."}, ...]'
    )
    msg = client.messages.create(model=LLM_MODEL, max_tokens=2500,
                                 messages=[{"role": "user", "content": prompt}])
    text = msg.content[0].text
    data = {d["i"]: d for d in json.loads(text[text.find("["): text.rfind("]") + 1])}
    base = fallback(matches, profile, lang)
    return [{"summary": data.get(i, {}).get("summary") or base[i]["summary"],
             "why": data.get(i, {}).get("why") or base[i]["why"]} for i in range(len(matches))]


def explain(matches: list[Match], profile: dict, lang: str) -> list[dict]:
    if not matches:
        return []
    if os.environ.get("ANTHROPIC_API_KEY"):
        try:
            return with_llm(matches, profile, lang)
        except Exception as e:  # le service ne doit jamais échouer à cause du LLM
            print(f"[explain] LLM indisponible, repli gratuit : {e}")
    return fallback(matches, profile, lang)
