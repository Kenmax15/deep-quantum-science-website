"""Classement des articles pour chaque abonné, sans LLM.

Les articles du jour sont encodés UNE SEULE FOIS avec bge-base (modèle de
recherche sémantique, gratuit, tourne sur CPU), puis comparés au profil de chaque
abonné. Le coût d'un abonné supplémentaire est donc quasi nul.

Un profil contient :
- des thèmes (phrases courtes, en anglais) : comparés comme des requêtes de recherche ;
- éventuellement les articles de l'abonné : comparés résumé contre résumé ;
- éventuellement des mots-clés : petit bonus s'ils apparaissent tels quels.

Seuils absolus : un jour sans article pertinent, la liste est vide au lieu d'être
remplie d'articles approximatifs.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from sentence_transformers import SentenceTransformer

from .arxiv_source import Paper

MODEL_NAME = "BAAI/bge-base-en-v1.5"
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "
THEME_THRESHOLD = 0.68   # similarité minimale thème ↔ article
SEED_THRESHOLD = 0.80    # similarité minimale article de l'abonné ↔ article
KEYWORD_BONUS = 0.03     # par mot-clé trouvé (3 au maximum)


@dataclass
class Match:
    paper: Paper
    score: float           # marge au-dessus du seuil (> 0 = retenu)
    matched_item: str      # thème, ou titre de l'article de l'abonné, le plus proche
    matched_kind: str      # "theme" | "seed"
    keyword_hits: list[str]
    raw_similarity: float = 0.0


def _paper_text(p: Paper) -> str:
    return f"{p.title}. {p.abstract}"


class Ranker:
    def __init__(self, model_name: str = MODEL_NAME):
        self.model = SentenceTransformer(model_name, device="cpu")

    def encode(self, texts: list[str]) -> np.ndarray:
        return self.model.encode(texts, batch_size=32, normalize_embeddings=True,
                                 show_progress_bar=False, convert_to_numpy=True)

    def encode_papers(self, papers: list[Paper]) -> np.ndarray:
        return self.encode([_paper_text(p) for p in papers])

    def rank(self, papers: list[Paper], paper_vecs: np.ndarray, profile: dict,
             seed_papers: list[Paper], top_k: int = 8, strictness: float = 0.0) -> list[Match]:
        """strictness > 0 rend la sélection plus exigeante, < 0 plus large (ex. ±0.02)."""
        labels, kinds, vecs, thresholds = [], [], [], []
        themes = profile.get("themes", [])
        if themes:
            vecs.append(self.encode([QUERY_PREFIX + t for t in themes]))
            labels += themes
            kinds += ["theme"] * len(themes)
            thresholds += [THEME_THRESHOLD + strictness] * len(themes)
        if seed_papers:
            vecs.append(self.encode([_paper_text(s) for s in seed_papers]))
            labels += [s.title for s in seed_papers]
            kinds += ["seed"] * len(seed_papers)
            thresholds += [SEED_THRESHOLD + strictness] * len(seed_papers)
        if not vecs or not papers:
            return []
        prof = np.vstack(vecs)
        sims = paper_vecs @ prof.T                       # (n_papers, n_profile)
        margins = sims - np.array(thresholds)[None, :]

        seed_ids = {s.arxiv_id for s in seed_papers}
        keywords = [k.lower() for k in profile.get("keywords", [])]
        out = []
        for i, p in enumerate(papers):
            if p.arxiv_id in seed_ids:
                continue
            j = int(margins[i].argmax())
            text = f"{p.title} {p.abstract}".lower()
            hits = [k for k in keywords if k.lower() in text]
            score = float(margins[i, j]) + KEYWORD_BONUS * min(len(hits), 3)
            if score >= 0:
                out.append(Match(p, score, labels[j], kinds[j], hits, float(sims[i, j])))
        out.sort(key=lambda m: m.score, reverse=True)
        return out[:top_k]
