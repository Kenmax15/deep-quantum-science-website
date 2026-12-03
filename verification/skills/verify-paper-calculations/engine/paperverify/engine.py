"""Claims, verdicts and results.

A claim is one statement of the paper. Its check returns points (label, paper value, reference
value). The engine compares them within the claim's tolerance and gives a verdict:

    VERIFIED              all points agree
    FAILS                 at least one point disagrees (the numbers are kept as evidence)
    CORRECTION VERIFIED   a proposed correction of a failing claim agrees (fix_of = that claim)
    NOTE                  a qualitative finding (e.g. a divergence), no comparison
    ERROR                 the check itself crashed (never counted as verified or failed)

Rules the engine enforces, learned the hard way:
  * a reference must be independent of the paper's derivation (stated in Claim.reference);
  * a reference must be shown to converge before any verdict (use checks.converged()).
"""
from __future__ import annotations

import dataclasses
import json
import time
import traceback
from typing import Callable


@dataclasses.dataclass
class Claim:
    id: str
    where: str                      # printed equation number(s) / section, e.g. "Eq. (54)"
    statement: str                  # short LaTeX statement shown in the report
    check: Callable[[], list]       # -> [(label, paper_value, reference_value), ...]
    rtol: float = 1e-8
    atol: float = 1e-12
    kind: str = "numeric"           # numeric | symbolic | note
    reference: str = ""             # how the reference value is obtained (must be independent)
    fix_of: str | None = None       # id of the claim this one corrects
    comment: str = ""


@dataclasses.dataclass
class Result:
    claim: Claim
    verdict: str
    worst_abs: float
    worst_ratio: float              # largest |paper − reference| / tolerance (≤ 1 ⇔ verified)
    points: list
    seconds: float
    error: str = ""


def _c(v):
    try:
        return complex(v)
    except TypeError:
        return complex(float(v))


def run(claims: list[Claim], log=print) -> list[Result]:
    results = []
    ids = {c.id for c in claims}
    for c in claims:
        if c.fix_of and c.fix_of not in ids:
            raise ValueError(f"{c.id}: fix_of={c.fix_of} is not a claim id")
        t0 = time.time()
        try:
            pts = c.check()
        except Exception:
            res = Result(c, "ERROR", float("nan"), float("nan"), [], time.time() - t0, traceback.format_exc(limit=3))
            results.append(res)
            log(f"[{'ERROR':>19}] {c.id:<30} {c.where:<18} check crashed")
            continue
        if c.kind == "note":
            verdict, wa, wr = "NOTE", 0.0, 0.0
        else:
            wa, wr = 0.0, 0.0
            for _, p, r in pts:
                d = abs(_c(p) - _c(r))
                tol = c.atol + c.rtol * abs(_c(r))
                wa = max(wa, d)
                wr = max(wr, d / tol if tol > 0 else (0.0 if d == 0 else float("inf")))
            verdict = "VERIFIED" if wr <= 1 else "FAILS"
            if verdict == "VERIFIED" and c.fix_of:
                verdict = "CORRECTION VERIFIED"
        res = Result(c, verdict, wa, wr, pts, time.time() - t0)
        results.append(res)
        log(f"[{verdict:>19}] {c.id:<30} {c.where:<18} worst abs {wa:.1e}  ratio {wr:.1e}  ({res.seconds:.1f}s)")
    return results


def summary(results: list[Result]) -> dict:
    fixed = {r.claim.fix_of for r in results if r.verdict == "CORRECTION VERIFIED"}
    prim = [r for r in results if not r.claim.fix_of]
    return {
        "verified": sum(r.verdict == "VERIFIED" for r in prim),
        "wrong": sum(r.verdict == "FAILS" for r in prim),
        "corrected": len(fixed),
        "notes": sum(r.verdict == "NOTE" for r in prim),
        "errors": sum(r.verdict == "ERROR" for r in results),
    }


def _num(v):
    z = _c(v)
    return z.real if z.imag == 0 else [z.real, z.imag]


def save(results: list[Result], path: str = "results.json", meta: dict | None = None) -> None:
    out = {"meta": meta or {}, "summary": summary(results), "claims": []}
    for r in results:
        out["claims"].append({
            "id": r.claim.id, "where": r.claim.where, "statement": r.claim.statement, "kind": r.claim.kind,
            "verdict": r.verdict, "worst_abs": r.worst_abs, "worst_ratio": r.worst_ratio,
            "tolerance": {"rtol": r.claim.rtol, "atol": r.claim.atol}, "reference": r.claim.reference,
            "fix_of": r.claim.fix_of, "comment": r.claim.comment, "error": r.error,
            "points": [[str(l), _num(p), _num(q)] for l, p, q in r.points],
        })
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False, default=float)
