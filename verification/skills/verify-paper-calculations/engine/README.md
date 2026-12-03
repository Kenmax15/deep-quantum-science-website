# paperverify

Independent verification of the analytical results of a physics or applied-mathematics paper,
ending in a styled PDF report (English, LaTeX typesetting, Deep Quantum Science red/grey palette).

```
pip install .                       # Python ≥ 3.10; pdflatex (TeX Live) for equation numbers and the report
paperverify fetch 2611.39252 work   # arXiv source → work/claims_raw.json, paper_flat.tex, printed equation numbers
python checks.py                    # your claims (see examples/) → results.json
paperverify report results.json findings.json out/
```

**Principles.** Each claim is checked against a reference that does not reuse the paper's
derivation (SymPy, direct quadrature, ODE integration, CODATA constants). Every numerical reference
must converge (`checks.converged`) before a verdict: in testing, two apparent errors were artefacts
of unconverged references. Findings cite the *printed* equation numbers, obtained by compiling the
source. A failure is reported only after a corrected variant (`Claim(..., fix_of=...)`) explains it,
or it is labelled as unexplained.

Building blocks in `paperverify.checks`: `symbolic_identity`, `numeric_identity`, `integral`,
`series`, `limit`, `growth`, `ode_residual`, `nu_derivatives`, `finite_hilbert`,
`chebyshev_weight_quad`, `converged`.

Tested on arXiv:2506.23385 (oscillatory integrals), 2611.39252 (airfoil theory, finite Hilbert
transforms) and 2611.41911 (quantum drift filtering, radiation physics).
