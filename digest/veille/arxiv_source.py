"""Récupération des articles arXiv : annonces du jour (RSS) et articles de référence (API).

Respecte les conditions d'utilisation d'arXiv : un seul appel groupé pour toutes
les catégories, et une pause de 3 s entre deux requêtes à l'API.
"""
from __future__ import annotations

import re
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass, field

import feedparser
from pylatexenc.latex2text import LatexNodes2Text

_l2t = LatexNodes2Text()

USER_AGENT = "DeepQ-Veille/0.1 (+https://deep-quantum-science.com)"
RSS_URL = "https://rss.arxiv.org/rss/{cats}"
API_URL = "https://export.arxiv.org/api/query?{query}"
_last_api_call = 0.0


@dataclass
class Paper:
    arxiv_id: str
    title: str
    abstract: str
    authors: list[str]
    categories: list[str] = field(default_factory=list)
    announce_type: str = "new"  # new | cross | replace | replace-cross

    @property
    def url(self) -> str:
        return f"https://arxiv.org/abs/{self.arxiv_id}"

    @property
    def text_for_embedding(self) -> str:
        # Format attendu par SPECTER2 : titre [SEP] résumé
        return f"{self.title} [SEP] {self.abstract}"


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def _clean(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def _name(s: str) -> str:
    """Convertit les accents LaTeX des noms d'auteurs (J\\'er\\'emie -> Jérémie)."""
    s = _clean(s)
    if "\\" not in s and "{" not in s:
        return s
    try:
        return _l2t.latex_to_text(s).strip()
    except Exception:
        return s


def fetch_todays_papers(categories: list[str], include_replacements: bool = False) -> list[Paper]:
    """Toutes les annonces du jour pour les catégories données, sans doublons."""
    feed = feedparser.parse(_get(RSS_URL.format(cats="+".join(categories))))
    papers: dict[str, Paper] = {}
    for e in feed.entries:
        arxiv_id = e.link.rsplit("/abs/", 1)[-1]
        desc = e.get("description", "")
        m = re.search(r"Announce Type:\s*([\w-]+)", desc)
        announce = m.group(1) if m else e.get("arxiv_announce_type", "new")
        if announce.startswith("replace") and not include_replacements:
            continue
        abstract = desc.split("Abstract:", 1)[-1]
        authors = [_name(a) for a in e.get("author", e.get("dc_creator", "")).split(",") if a.strip()]
        papers[arxiv_id] = Paper(
            arxiv_id=arxiv_id,
            title=_clean(e.title),
            abstract=_clean(abstract),
            authors=authors,
            categories=[t.term for t in e.get("tags", [])],
            announce_type=announce,
        )
    return list(papers.values())


def fetch_papers_by_id(ids: list[str]) -> list[Paper]:
    """Métadonnées d'articles précis (pour construire le profil d'un abonné)."""
    global _last_api_call
    if not ids:
        return []
    wait = 3 - (time.time() - _last_api_call)
    if wait > 0:
        time.sleep(wait)
    query = urllib.parse.urlencode({"id_list": ",".join(ids), "max_results": len(ids)})
    feed = feedparser.parse(_get(API_URL.format(query=query)))
    _last_api_call = time.time()
    out = []
    for e in feed.entries:
        arxiv_id = re.sub(r"v\d+$", "", e.id.rsplit("/abs/", 1)[-1])
        out.append(Paper(
            arxiv_id=arxiv_id,
            title=_clean(e.title),
            abstract=_clean(e.summary),
            authors=[_name(a.name) for a in e.get("authors", [])],
            categories=[t.term for t in e.get("tags", [])],
        ))
    return out
