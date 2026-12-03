"""Command line: paperverify fetch | numbers | report."""
from __future__ import annotations

import argparse
import json
import pathlib

from . import arxiv, report


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(prog="paperverify", description="Independent verification of a paper's analytical results.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch", help="download an arXiv source and list its equations (claims_raw.json)")
    f.add_argument("arxiv_id"); f.add_argument("workdir")
    n = sub.add_parser("numbers", help="printed equation numbers from a LaTeX compilation (label -> number)")
    n.add_argument("main_tex"); n.add_argument("--out", default=None)
    r = sub.add_parser("report", help="build the PDF report")
    r.add_argument("results_json"); r.add_argument("findings_json"); r.add_argument("outdir")
    a = ap.parse_args(argv)
    if a.cmd == "fetch":
        info = arxiv.fetch(a.arxiv_id, a.workdir)
        nums = arxiv.label_numbers(info["main_tex"])
        info["label_numbers"] = nums
        pathlib.Path(a.workdir, "claims_raw.json").write_text(json.dumps(info, indent=1, ensure_ascii=False))
        print(f"{info['title']}\n{info['n_numbered']} numbered equations, {len(nums)} labels resolved"
              f" -> {pathlib.Path(a.workdir, 'claims_raw.json')}")
    elif a.cmd == "numbers":
        nums = arxiv.label_numbers(a.main_tex)
        txt = json.dumps(nums, indent=1)
        pathlib.Path(a.out).write_text(txt) if a.out else print(txt)
    elif a.cmd == "report":
        print(report.build(a.results_json, a.findings_json, a.outdir))


if __name__ == "__main__":
    main()
