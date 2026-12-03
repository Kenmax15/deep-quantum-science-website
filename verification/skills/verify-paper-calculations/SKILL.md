---
name: verify-paper-calculations
description: Independently verify the analytical calculations of a physics or applied-mathematics paper (arXiv ID or LaTeX source) and deliver a styled PDF verification report citing printed equation numbers.
---

# Verify the calculations of a paper

Goal: for any author's paper, decide which equations hold as printed, which are wrong, and what
the correct form is, with evidence a referee would accept. Output: a PDF report in English
(LaTeX typesetting, red/grey Deep Quantum Science style) plus the reproducible check script.

## 0. Install the engine (once per session)

```bash
pip install --break-system-packages <this skill's folder>/engine
which pdflatex || apt-get install -y texlive-latex-extra texlive-fonts-recommended texlive-science texlive-publishers
```

The engine provides the `paperverify` CLI and the Python API (`Claim`, `run`, `save`,
`paperverify.checks`). `engine/examples/` holds two complete worked check files; read one before
writing your own.

## 1. Fetch and read

```bash
paperverify fetch <arXiv-id> work        # or put the .tex sources in work/src and run `paperverify numbers work/src/main.tex`
```

This writes `work/claims_raw.json` (every numbered equation with label, LaTeX and context),
`work/paper_flat.tex`, and the **printed** equation numbers obtained by compiling the source.
Always cite printed numbers ("Eq. (54)"), never internal labels.

Read `paper_flat.tex` in full for short papers, otherwise the sections carrying the main results.
Note definitions, conventions (signs, units, normalisations) and the parameter values used for any
quoted number.

## 2. Choose the claims

Prioritise, in this order: the main results (boxed or in the abstract); closed forms and their
limits; identities used downstream; every number quoted in the text or tables; initial/boundary
conditions; scaling laws and exponents. 10–30 claims is typical. Skip purely qualitative statements.

## 3. Build independent references

A reference must **not reuse the paper's derivation**. Typical choices:

| Claim type | Reference |
|---|---|
| algebraic identity, closed form | `symbolic_identity` (SymPy), random-point fallback |
| integral, transform, special function | direct quadrature (`integral`, `finite_hilbert`, mpmath) |
| solution of an ODE / dynamics | numerical integration from the original equations (`ode_residual`, `mp.odefun`, DOP853) |
| series, asymptotics, limits | `series`, `limit`, `growth` (detects divergence) |
| quoted numbers | recompute from CODATA (`scipy.constants`); tolerance = printed precision |
| physics formula | derive from first principles (Maxwell, Liénard, Hamiltonian…) in SymPy |

**Every numerical reference goes through `checks.converged`** (two or more accuracy settings:
precision, cutoff, step). If it raises `NotConverged`, improve the reference; never report a
failure from an unconverged reference. In testing this rule prevented two false alarms.

Write `work/checks_<id>.py` with one `Claim(id, where, statement, check, rtol, atol, kind,
reference)` per claim. `where` = printed number(s); `statement` = short LaTeX (escape `%`).

## 4. Run and investigate

```bash
cd work && python checks_<id>.py          # → results.json, verdicts VERIFIED / FAILS / NOTE / ERROR
```

For every FAILS:
1. Suspect your reference first (convention, sign of a transform, branch cut, unit, quadrature).
   Re-derive it a second, different way.
2. If the paper is wrong, find the smallest correction (sign, factor, index, typo) and add it as
   `Claim(..., fix_of="<failing id>")`; a CORRECTION VERIFIED is the strongest finding.
3. Check whether the error propagates (later equations, figures, code) or is a transcription slip.
4. If the author published code, inspect it: it may be right where the paper is wrong.

ERROR means the check crashed: fix it, do not report it.

## 5. Write findings.json and the report

Schema: see the docstring of `paperverify/report.py`. Contents:
- `headline`: one sentence verdict; `summary`: 2–3 sentences.
- `actions`: what the author should change, most important first, each starting with the printed
  equation number.
- `findings`: one box per issue (`style: "error"`, chips `error`/`corrected`/`diverges`) and a few
  boxes grouping what was verified (`style: "good"`, chip `verified`). State the evidence numerically.
- `labels`: short names for the deviation map; `method`: the independent references used.

```bash
paperverify report results.json findings.json out/
```

## 6. Check before delivering

Render the PDF pages to PNG and look at them (title, tiles, table rows not cut). Re-read every
finding against the paper: right equation number, right sign, the author's notation. Separate
clearly: errors in equations, slips in quoted numbers, and suggestions. Be fair: say when the paper
is right. Deliver the PDF, `checks_<id>.py` and `results.json`.
