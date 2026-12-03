"""PDF verification report in the Deep Quantum Science style (red & grey palette).

    paperverify report results.json findings.json out/

results.json  written by engine.save()
findings.json written by the agent (or by hand):
{
  "paper":   {"id": "arXiv:2506.23385", "title": "...", "authors": "A. B. Author and C. D. Author", "date": "3 December 2026"},
  "headline": "The main result holds; the printed I_4 and I_5 do not.",          (LaTeX allowed)
  "summary":  "Two or three sentences ...",                                       (LaTeX)
  "actions":  ["\\textbf{Eq.~(54):} ...", ...],                                    (LaTeX items, most important first)
  "findings": [{"title": "...", "chips": ["error", "corrected"], "body": "LaTeX", "style": "error|good",
                "figure": {"file": "fig.pdf", "caption": "LaTeX"}}],
  "labels":   {"claim_id": "matplotlib mathtext label for the deviation map"},
  "method":   "LaTeX paragraph(s): the independent references",
  "reproduce": "LaTeX (optional)"
}
"""
from __future__ import annotations

import json
import re
import math
import pathlib
import shutil
import subprocess

import mpmath as mp

HERE = pathlib.Path(__file__).parent
RED, RED_L, G1, G2, G4, G5, BLACK = "#C5171D", "#EDA0A1", "#4E4E4E", "#858584", "#C8C8C8", "#E4E5E4", "#171716"
CHIPS = {"verified": r"\ok", "error": r"\ko", "corrected": r"\fixed", "diverges": r"\divr", "note": r"\chip{GrisFond}{Anthracite}{NOTE}"}


def _cornu(path: pathlib.Path) -> None:
    pts = []
    for i in range(701):
        t = -3.4 + 6.8 * i / 700
        pts.append(f"({float(mp.fresnelc(t)):.4f},{float(mp.fresnels(t)):.4f})")
    path.write_text("\\newcommand{\\cornupath}{" + " -- ".join(pts) + "}\n")


def _sci(x: float) -> str:
    if x == 0:
        return "exact"
    if not math.isfinite(x):
        return "--"
    e = int(math.floor(math.log10(abs(x))))
    m = x / 10 ** e
    if -2 <= e <= 2:
        return f"${x:.3g}$"
    return f"${m:.1f}\\times10^{{{e}}}$" if round(m, 1) != 1.0 else f"$10^{{{e}}}$"


def deviation_map(res: dict, labels: dict, out: pathlib.Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "serif", "font.serif": ["TeX Gyre Pagella", "Palatino", "DejaVu Serif"],
                         "mathtext.fontset": "cm", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": G2, "xtick.color": G1, "ytick.color": G1})
    rows = [c for c in res["claims"] if not c.get("fix_of") and c["verdict"] in ("VERIFIED", "FAILS")]
    floor = 1e-8
    fig, ax = plt.subplots(figsize=(6.9, 0.2 * len(rows) + 0.9))
    for i, c in enumerate(rows):
        r = c["worst_ratio"]
        v = min(max(r if math.isfinite(r) else 1e9, floor), 1e9)
        bad = c["verdict"] == "FAILS"
        ax.plot([floor, v], [i, i], color=RED_L if bad else G4, lw=2.2, solid_capstyle="round", zorder=1)
        ax.plot(v, i, "o", ms=5.5, color=RED if bad else G1, zorder=2)
        if r == 0:
            ax.text(floor * 2.2, i, "exact", va="center", fontsize=7, color=G2)
    ax.axvspan(floor, 1, color=G5, lw=0, zorder=0)
    ax.axvline(1, color=G2, lw=0.8, ls=(0, (3, 2)))
    ax.text(0.8, -0.9, "within tolerance", fontsize=7.5, color=G1, ha="right", va="bottom")
    ax.text(1.25, -0.9, "beyond tolerance", fontsize=7.5, color=RED, ha="left", va="bottom")
    ax.set_xscale("log"); ax.set_xlim(floor, 2e9); ax.set_ylim(len(rows) - 0.5, -1.4)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([labels.get(c["id"], c["where"]) for c in rows], fontsize=8)
    for t, c in zip(ax.get_yticklabels(), rows):
        if c["verdict"] == "FAILS":
            t.set_color(RED)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("largest deviation from the reference, in units of the check's tolerance")
    fig.savefig(out, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def _table(res: dict) -> str:
    fixes = {c["fix_of"]: c for c in res["claims"] if c.get("fix_of")}
    lines = []
    for c in res["claims"]:
        if c.get("fix_of"):
            continue
        v = c["verdict"]
        chip = {"VERIFIED": r"\ok", "FAILS": r"\ko", "NOTE": r"\divr" if "diverg" in (c["comment"] + c["statement"]).lower() else CHIPS["note"],
                "ERROR": r"\chip{GrisClair}{white}{NOT RUN}"}[v]
        dev = "symbolic" if c["kind"] == "symbolic" and c["worst_abs"] == 0 else _sci(c["worst_ratio"]) if v != "NOTE" else "--"
        if c["id"] in fixes and fixes[c["id"]]["verdict"] == "CORRECTION VERIFIED":
            chip += r"\ \fixed"
            dev = f"{dev}\\ $\\to$\\ {_sci(fixes[c['id']]['worst_ratio'])}"
        stmt = re.sub(r"(?<!\\)%", r"\\%", c["statement"])      # a bare % would comment out the row
        lines.append(f"{stmt} & {c['where'].replace('Eq. ', 'Eq.~').replace('Eqs. ', 'Eqs.~')} & {chip} & {dev}\\\\")
    return "\n".join(lines)


def build(results_json: str, findings_json: str, outdir: str, name: str = "report") -> pathlib.Path:
    res = json.loads(pathlib.Path(results_json).read_text())
    fnd = json.loads(pathlib.Path(findings_json).read_text())
    out = pathlib.Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    _cornu(out / "cornu.tex")
    deviation_map(res, fnd.get("labels", {}), out / "fig_deviation.pdf")
    for f in fnd.get("findings", []):
        if f.get("figure"):
            src = pathlib.Path(f["figure"]["file"])
            if not src.is_absolute():
                src = pathlib.Path(findings_json).parent / src
            shutil.copy(src, out / src.name)
            f["figure"]["file"] = src.name
    S = res["summary"]
    p = fnd["paper"]
    pre = (HERE / "templates" / "preamble.tex").read_text().replace("<<FOOTER>>", p["id"])
    tiles = (r"\begin{tcbraster}[raster columns=4,raster equal height,raster column skip=6pt]" "\n"
             rf"\begin{{tile}}\tileicon{{\iconok}}\\[2pt]\bignum{{Anthracite}}{{{S['verified']}}}\\\tilelabel{{verified as printed}}\end{{tile}}" "\n"
             + (r"\begin{tile}[colframe=RougePrincipal,boxrule=0.9pt]" if S['wrong'] else r"\begin{tile}") + rf"\tileicon{{\iconko}}\\[2pt]\bignum{{RougePrincipal}}{{{S['wrong']}}}\\\tilelabel{{wrong as printed}}\end{{tile}}" "\n" +
             rf"\begin{{tile}}\tileicon{{\iconfix}}\\[2pt]\bignum{{RougeMoyen}}{{{S['corrected']}}}\\\tilelabel{{corrections confirmed}}\end{{tile}}" "\n"
             rf"\begin{{tile}}\tileicon{{\icondiv}}\\[2pt]\bignum{{GrisMoyen}}{{{S['notes']}}}\\\tilelabel{{other findings}}\end{{tile}}" "\n"
             r"\end{tcbraster}")
    actions = "\n".join(rf"  \item {a}" for a in fnd.get("actions", []))
    blocks = []
    for f in fnd.get("findings", []):
        env = "good" if f.get("style") == "good" else "finding"
        chips = r"\ ".join(CHIPS.get(c, "") for c in f.get("chips", []))
        blocks.append(rf"\begin{{{env}}}{{{f['title']}\hfill{chips}}}" "\n" + f["body"] + "\n" + rf"\end{{{env}}}")
        if f.get("figure"):
            blocks.append(rf"\begin{{center}}\includegraphics[width=\linewidth]{{{f['figure']['file']}}}\end{{center}}"
                          "\n" + rf"{{\small\color{{Anthracite}}{f['figure'].get('caption', '')}}}")
    doc = pre + r"""\begin{document}
\thispagestyle{first}
\begin{tikzpicture}[remember picture,overlay]
  \fill[Noir] (current page.north west) rectangle ($(current page.north east)+(0,-5.4cm)$);
  \fill[RougePrincipal] ($(current page.north west)+(0,-5.4cm)$) rectangle ($(current page.north east)+(0,-5.55cm)$);
  \node[anchor=north west,text width=13.4cm,align=left,inner sep=0pt] at ($(current page.north west)+(2.1cm,-1.15cm)$) {%
    \hyphenpenalty=10000\exhyphenpenalty=10000\rightskip=0pt plus 4em
    {\sffamily\scriptsize\bfseries\color{RougeClair}V E R I F I C A T I O N \enspace R E P O R T\enspace \textperiodcentered\enspace """ + p["id"] + r"""}\\[7pt]
    {\color{white}""" + (r"\fontsize{20}{24}" if len(p["title"]) <= 60 else r"\fontsize{16.5}{20}") + r"""\selectfont """ + p["title"] + r"""}\\[8pt]
    {\sffamily\small\color{GrisTresClair}""" + p["authors"] + r""" \textperiodcentered\ checked on """ + p["date"] + r""" \textperiodcentered\ Deep Quantum Science}};
  \begin{scope}[shift={($(current page.north east)+(-2.75cm,-2.7cm)$)},x=2.6cm,y=2.6cm]
    \clip (-1.1,-0.87) rectangle (1.1,0.87);
    \draw[RougeClair,line width=0.7pt,opacity=0.85] \cornupath;
    \fill[RougePrincipal] (0.5,0.5) circle (0.022) (-0.5,-0.5) circle (0.022);
  \end{scope}
\end{tikzpicture}
\vspace*{4.05cm}

{\sffamily\large\bfseries Summary\quad}{\large """ + fnd.get("headline", "") + r"""}

""" + fnd.get("summary", "") + "\n\n" + tiles + r"""

\subsection*{What to change before the next version}
\begin{enumerate}[label={\color{RougePrincipal}\sffamily\bfseries\arabic*},leftmargin=1.4em,itemsep=2pt,topsep=2pt]
""" + actions + r"""
\end{enumerate}

\clearpage
\section{Deviation map}
Each line is one statement of the paper. The dot shows its largest deviation from an independent reference, divided by the tolerance of that check: grey dots inside the shaded band are verified, red dots are errors.

\begin{center}\includegraphics[width=\linewidth]{fig_deviation.pdf}\end{center}

\section{Findings}
""" + "\n\n".join(blocks) + r"""

\clearpage
\section{All checks}
\renewcommand{\arraystretch}{1.55}
\small
\begin{tabularx}{\linewidth}{@{}>{\raggedright\arraybackslash}X l l r@{}}
\toprule
\sffamily\bfseries Statement & \sffamily\bfseries Where & \sffamily\bfseries Verdict & \sffamily\bfseries Deviation\,/\,tolerance\\
\midrule
""" + _table(res) + r"""
\bottomrule
\end{tabularx}
\normalsize

\section{Method}
""" + fnd.get("method", "") + "\n" + (r"\section{Reproduce}" + "\n" + fnd["reproduce"] if fnd.get("reproduce") else "") + r"""
\end{document}
"""
    tex = out / f"{name}.tex"
    tex.write_text(doc)
    for _ in range(2):
        r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", tex.name], cwd=out,
                           capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        err = [l for l in r.stdout.splitlines() if l.startswith("!")]
        raise RuntimeError("LaTeX failed: " + "; ".join(err[:3]) + f" (see {out / (name + '.log')})")
    return out / f"{name}.pdf"
