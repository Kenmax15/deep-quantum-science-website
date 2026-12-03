"""Exécution quotidienne : python -m veille.run subscribers.json [--out out/]

1. Récupère en un seul appel les annonces du jour pour toutes les catégories des abonnés.
2. Encode ces articles une seule fois.
3. Pour chaque abonné : classement, explications, e-mail (écrit dans --out ;
   l'envoi réel se branche ensuite sur un service comme Brevo ou Postmark).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import time

from .arxiv_source import fetch_papers_by_id, fetch_todays_papers
from .email_render import render
from .explain import explain
from .i18n import lang_of
from .ranker import Ranker


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("subscribers")
    ap.add_argument("--out", default="out")
    args = ap.parse_args()

    subs = json.loads(pathlib.Path(args.subscribers).read_text(encoding="utf-8"))
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    cats = sorted({c for s in subs for c in s["categories"]})
    papers = fetch_todays_papers(cats)
    print(f"{len(papers)} nouveaux articles dans {len(cats)} catégories")
    if not papers:
        print("Pas d'annonce aujourd'hui (week-end ou jour férié) : aucun e-mail envoyé.")
        return

    ranker = Ranker()
    vecs = ranker.encode_papers(papers)
    print(f"Encodage terminé en {time.time() - t0:.0f} s")

    today = dt.date.today()
    for s in subs:
        in_cats = [i for i, p in enumerate(papers) if set(p.categories) & set(s["categories"])]
        pool = [papers[i] for i in in_cats]
        seeds = fetch_papers_by_id(s.get("seed_arxiv_ids", []))
        matches = ranker.rank(pool, vecs[in_cats], s, seeds,
                              top_k=s.get("max_papers", 8), strictness=s.get("strictness", 0.0))
        lang = lang_of(s)   # anglais par défaut ; l'abonné choisit sa langue
        notes = explain(matches, s, lang)
        subject, html, text = render(s, matches, notes, today)
        slug = s["email"].split("@")[0]
        (out / f"{slug}.html").write_text(html, encoding="utf-8")
        (out / f"{slug}.txt").write_text(f"Subject: {subject}\n\n{text}", encoding="utf-8")
        print(f"\n== {s['email']} [{lang}] : {len(matches)} article(s) sur {len(pool)} | {subject}")
        for m in matches:
            print(f"  {m.score:5.2f}  sim={m.raw_similarity:.3f}  {m.paper.arxiv_id}  {m.paper.title[:80]}"
                  f"  <- {m.matched_item[:50]}{'  kw=' + ','.join(m.keyword_hits) if m.keyword_hits else ''}")
    print(f"\nTerminé en {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
