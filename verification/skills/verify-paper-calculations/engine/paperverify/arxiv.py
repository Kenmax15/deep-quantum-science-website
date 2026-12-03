"""Get a paper's LaTeX source and list its displayed equations.

    paperverify fetch 2506.23385 work/          # downloads, unpacks, writes work/claims_raw.json

The equation list is the starting point of a verification: one entry per numbered line,
with its label, the LaTeX, the section it sits in and the sentence before it. Numbering
follows LaTeX's rules for the common environments (equation, align, eqnarray, gather,
multline, with \\nonumber / \\notag / starred forms); it is a guide, and the agent checks it
against the PDF when a number matters.
"""
from __future__ import annotations

import gzip
import io
import json
import pathlib
import re
import tarfile
import urllib.request

UA = "paperverify/0.1 (+https://deep-quantum-science.com)"
NUMBERED = {"equation", "align", "eqnarray", "gather", "multline", "flalign", "alignat"}
ALL_ENVS = NUMBERED | {e + "*" for e in NUMBERED} | {"displaymath"}


def download(arxiv_id: str, dest: str | pathlib.Path) -> pathlib.Path:
    """Download the e-print of an arXiv paper and unpack it into dest. Returns the main .tex file."""
    dest = pathlib.Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    url = f"https://arxiv.org/e-print/{arxiv_id}"
    data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120).read()
    try:
        with tarfile.open(fileobj=io.BytesIO(data)) as tf:
            for m in tf.getmembers():                      # refuse paths that leave dest
                p = (dest / m.name).resolve()
                if not str(p).startswith(str(dest.resolve())) or m.issym() or m.islnk():
                    continue
                tf.extract(m, dest)
    except tarfile.ReadError:
        try:
            text = gzip.decompress(data)
        except OSError:
            text = data
        (dest / "main.tex").write_bytes(text)
    return main_tex(dest)


def main_tex(folder: str | pathlib.Path) -> pathlib.Path:
    folder = pathlib.Path(folder)
    cands = [p for p in folder.rglob("*.tex") if re.search(r"\\documentclass", p.read_text(errors="replace"))]
    if not cands:
        raise FileNotFoundError("no .tex file with \\documentclass")
    return max(cands, key=lambda p: p.stat().st_size)


def strip_comments(tex: str) -> str:
    return re.sub(r"(?<!\\)%.*", "", tex)


def inline_inputs(path: pathlib.Path, depth: int = 0) -> str:
    tex = strip_comments(path.read_text(errors="replace"))
    if depth > 5:
        return tex

    def rep(m):
        name = m.group(2)
        for cand in (path.parent / name, path.parent / (name + ".tex")):
            if cand.is_file():
                return inline_inputs(cand, depth + 1)
        return ""
    return re.sub(r"\\(input|include)\{([^}]+)\}", rep, tex)


def macros(tex: str) -> dict:
    """\\newcommand / \\renewcommand / \\def definitions (name -> (nargs, body)), for reading formulas."""
    out = {}
    for m in re.finditer(r"\\(?:re)?newcommand\*?\{?\\([A-Za-z]+)\}?(?:\[(\d)\])?\{", tex):
        body, i, level = [], m.end(), 1
        while i < len(tex) and level:
            c = tex[i]
            level += (c == "{") - (c == "}")
            if level:
                body.append(c)
            i += 1
        out[m.group(1)] = (int(m.group(2) or 0), "".join(body))
    for m in re.finditer(r"\\def\\([A-Za-z]+)\{([^{}]*)\}", tex):
        out.setdefault(m.group(1), (0, m.group(2)))
    return out


def equations(tex: str) -> list[dict]:
    """Displayed equations in order, with LaTeX numbering, labels, section and context."""
    body = tex[tex.find("\\begin{document}"):] if "\\begin{document}" in tex else tex
    env_re = re.compile(r"\\begin\{(" + "|".join(re.escape(e) for e in sorted(ALL_ENVS, key=len, reverse=True)) + r")\}(.*?)\\end\{\1\}", re.S)
    sec_re = re.compile(r"\\(?:sub)*section\*?\{([^}]*)\}")
    out, num, appendix = [], 0, False
    # \[ ... \] displays (unnumbered)
    spans = [(m.start(), m.end(), m.group(1), m.group(2)) for m in env_re.finditer(body)]
    spans += [(m.start(), m.end(), "displaymath", m.group(1)) for m in re.finditer(r"\\\[(.*?)\\\]", body, re.S)]
    spans.sort()
    for start, end, env, content in spans:
        if "\\appendix" in body[:start] and not appendix:
            appendix = True
        before = body[:start]
        secs = sec_re.findall(before)
        section = secs[-1] if secs else ""
        ctx = re.sub(r"\s+", " ", re.sub(r"\\(cite|ref|eqref|label)\{[^}]*\}", "", before[-500:])).strip()
        starred = env.endswith("*") or env == "displaymath"
        multi = env.rstrip("*") in {"align", "eqnarray", "gather", "multline", "flalign", "alignat"} and env.rstrip("*") != "multline"
        lines = re.split(r"\\\\(?![a-zA-Z])", content) if multi else [content]
        pending_label = None
        for line in lines:
            if not line.strip():
                continue
            labels = re.findall(r"\\label\{([^}]+)\}", line) or (re.findall(r"\\label\{([^}]+)\}", content) if not multi else [])
            numbered = not starred and not re.search(r"\\(nonumber|notag)", line)
            if multi and labels and not numbered:      # LaTeX gives the label to the next numbered line
                pending_label, labels = labels[0], []
            elif numbered and not labels and pending_label:
                labels, pending_label = [pending_label], None
            if numbered:
                num += 1
            clean = re.sub(r"\\(label|nonumber|notag)(\{[^}]*\})?", "", line).strip()
            out.append({"number": num if numbered else None, "label": labels[0] if labels else None, "env": env,
                        "latex": re.sub(r"\s+", " ", clean), "section": section, "context": ctx[-300:],
                        "appendix": appendix})
    # equations of one numbered multi-line display without \nonumber carry their own numbers already;
    # a single \label inside a split/aligned block numbers the whole block once (handled by 'equation').
    return out


def fetch(arxiv_id: str, workdir: str | pathlib.Path) -> dict:
    workdir = pathlib.Path(workdir)
    main = download(arxiv_id, workdir / "src")
    tex = inline_inputs(main)
    eqs = equations(tex)
    title = re.search(r"\\title(?:\[[^]]*\])?\{(.*?)\}\s*\n", tex, re.S)
    authors = re.findall(r"\\author(?:\[[^]]*\])?\{([^}]*)\}", tex)
    info = {"arxiv": arxiv_id, "main_tex": str(main), "title": re.sub(r"\s+", " ", title.group(1)).strip() if title else "",
            "authors": authors, "n_equations": len(eqs), "n_numbered": sum(e["number"] is not None for e in eqs),
            "macros": {k: v[1] for k, v in macros(tex).items()}, "equations": eqs}
    (workdir / "claims_raw.json").write_text(json.dumps(info, indent=1, ensure_ascii=False))
    (workdir / "paper_flat.tex").write_text(tex)
    return info


def label_numbers(main: str | pathlib.Path, max_tries: int = 15) -> dict:
    """Printed equation numbers, read from the .aux of a real LaTeX compilation of the source.

    Missing packages are skipped one by one (the numbering does not depend on them).
    Returns {label: printed number}; empty if LaTeX cannot run.
    """
    import shutil
    import subprocess
    import tempfile
    main = pathlib.Path(main)
    if not shutil.which("pdflatex"):
        return {}
    work = pathlib.Path(tempfile.mkdtemp(prefix="pv_tex_"))
    for p in main.parent.rglob("*"):
        if p.is_file():
            q = work / p.relative_to(main.parent)
            q.parent.mkdir(parents=True, exist_ok=True)
            q.write_bytes(p.read_bytes())
    tex_path = work / main.name
    tex = tex_path.read_text(errors="replace")
    for _ in range(max_tries):
        tex_path.write_text(tex)
        r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-draftmode", tex_path.name], cwd=work,
                           capture_output=True, text=True, timeout=300)
        miss = re.search(r"File `([^']+)\.(sty|cls)' not found", r.stdout)
        if not miss:
            break
        name, kind = miss.groups()
        if kind == "cls":
            tex = re.sub(r"\\documentclass(\[[^\]]*\])?\{" + re.escape(name) + r"\}", r"\\documentclass{article}", tex, flags=re.S)
        else:
            tex = re.sub(r"\\usepackage(\[[^\]]*\])?\s*\{([^}]*\b" + re.escape(name) + r"\b[^}]*)\}",
                         lambda m: "\\usepackage" + (m.group(1) or "") + "{" + ",".join(x for x in m.group(2).split(",") if x.strip() != name) + "}",
                         tex)
            tex = tex.replace("\\usepackage{}", "")
    subprocess.run(["pdflatex", "-interaction=nonstopmode", "-draftmode", tex_path.name], cwd=work, capture_output=True, timeout=300)
    aux = tex_path.with_suffix(".aux")
    if not aux.exists():
        return {}
    return dict(re.findall(r"\\newlabel\{([^}]+)\}\{\{([^}]*)\}", aux.read_text(errors="replace")))
