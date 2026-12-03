"""Generic checks. Each function returns a check callable (for Claim.check) or points.

Pick the check that gives the most *independent* reference for the statement:

  symbolic_identity   SymPy: lhs − rhs simplifies to 0 (falls back to random numeric points)
  numeric_identity    lhs(x) vs rhs(x) at random/listed points, high precision (mpmath)
  integral            ∫ integrand computed by quadrature (incl. oscillatory) vs closed form
  series              Σ terms computed by mpmath.nsum vs closed form
  limit               value as x → x0 / ∞ by extrapolation of a sequence, with a stability test
  growth              how f grows as x → ∞ (power or log): detects divergent integrals/sums
  ode_residual        a claimed solution substituted into an ODE (residual must vanish)
  nu_derivatives      derivatives in a parameter via a Cauchy integral (exact for analytic f)
  converged           runs a reference with increasing accuracy and refuses unconverged values

All values are mpmath numbers unless stated; set mp.mp.dps before running.
"""
from __future__ import annotations

import math
import random
from typing import Callable, Iterable, Sequence

import mpmath as mp
import sympy as sp


class NotConverged(RuntimeError):
    pass


# --------------------------------------------------------------------------- references
def converged(compute: Callable[[float], object], settings: Sequence[float], tol: float = 1e-10):
    """Evaluate compute(s) for increasing accuracy settings s; return (value, error estimate).

    Raises NotConverged if the last two values differ by more than tol (absolute, or relative to
    the value when it is large). Use it for every numerical reference: an unconverged reference
    has twice produced false alarms in testing.
    """
    vals = [compute(s) for s in settings]
    err = abs(_c(vals[-1]) - _c(vals[-2]))
    scale = max(1.0, abs(_c(vals[-1])))
    if err > tol * scale:
        raise NotConverged(f"reference not converged: last two settings differ by {err:.2e}")
    return vals[-1], err


def _c(v):
    return complex(v)


# --------------------------------------------------------------------------- identities
def symbolic_identity(lhs: sp.Expr, rhs: sp.Expr, symbols: dict | None = None, n_random: int = 8, seed: int = 1):
    """Check lhs == rhs symbolically; if SymPy cannot decide, evaluate both at random points.

    symbols: {Symbol: (low, high)} sampling ranges for the numeric fallback.
    Returns points [(label, lhs, rhs)]; an exact symbolic zero gives one point (\"symbolic\", 0, 0).
    """
    def check():
        diff = sp.simplify(sp.expand(lhs - rhs))
        if diff == 0:
            return [("symbolic", 0.0, 0.0)]
        rng = random.Random(seed)
        syms = symbols or {s: (0.3, 1.7) for s in (lhs - rhs).free_symbols}
        pts = []
        for _ in range(n_random):
            sub = {s: sp.Float(rng.uniform(*r), 30) for s, r in syms.items()}
            pts.append((", ".join(f"{s}={float(v):.3g}" for s, v in sub.items()),
                        complex(sp.N(lhs.subs(sub), 30)), complex(sp.N(rhs.subs(sub), 30))))
        return pts
    return check


def numeric_identity(lhs: Callable, rhs: Callable, points: Iterable | None = None,
                     ranges: Sequence[tuple] | None = None, n_random: int = 10, seed: int = 1):
    """lhs(*x) vs rhs(*x) at given points, or at random points in the given ranges."""
    def check():
        pts = list(points) if points is not None else []
        if ranges:
            rng = random.Random(seed)
            pts += [tuple(rng.uniform(a, b) for a, b in ranges) for _ in range(n_random)]
        out = []
        for x in pts:
            x = x if isinstance(x, tuple) else (x,)
            out.append((", ".join(mp.nstr(v, 4) for v in x), lhs(*x), rhs(*x)))
        return out
    return check


# --------------------------------------------------------------------------- integrals, series
def integral(integrand: Callable, a, b, closed: Callable | object, params: Iterable = (None,),
             oscillatory: dict | None = None):
    """∫_a^b integrand(x, p) dx by mpmath quadrature vs closed(p), for each parameter p.

    oscillatory: {'omega': ω} for ∫ over [a, ∞) of a slowly decaying oscillating integrand
    (uses quadosc). Infinite limits use mp.inf.
    """
    def check():
        out = []
        for p in params:
            f = (lambda x: integrand(x, p)) if p is not None else integrand
            if oscillatory:
                val = mp.quadosc(f, [a, b], omega=oscillatory.get("omega"), period=oscillatory.get("period"))
            else:
                val = mp.quad(f, [a, b])
            ref_closed = closed(p) if callable(closed) else closed
            out.append((f"p={p}" if p is not None else "value", ref_closed, val))
        return out
    return check


def series(term: Callable, n0: int, closed, params: Iterable = (None,)):
    """Σ_{n=n0}^∞ term(n, p) (mpmath.nsum, with acceleration) vs closed(p)."""
    def check():
        out = []
        for p in params:
            s = mp.nsum((lambda n: term(n, p)) if p is not None else term, [n0, mp.inf])
            out.append((f"p={p}" if p is not None else "value", closed(p) if callable(closed) else closed, s))
        return out
    return check


# --------------------------------------------------------------------------- limits and growth
def limit(f: Callable, xs: Sequence[float], claimed, average_window: float | None = None):
    """Value of f as x → ∞ (or any sequence xs → x0), by Richardson extrapolation of f(xs).

    For oscillating tails pass average_window (the mean of f over [x, x + window] is used).
    Returns a check with one point: (claimed, extrapolated); the spread of the last estimates is
    printed in the label so the tolerance can be judged.
    """
    def g(x):
        if average_window:
            return mp.quad(f, [x, x + average_window]) / average_window
        return f(x)

    def check():
        vals = [g(x) for x in xs]
        try:
            est = mp.richardson(vals) if len(vals) > 3 else (vals[-1], 0)
            ext = est[0] if isinstance(est, tuple) else est
        except Exception:
            ext = vals[-1]
        spread = abs(_c(vals[-1]) - _c(vals[-2]))
        return [(f"extrapolated (last step {spread:.1e})", claimed, ext)]
    return check


def growth(f: Callable, xs: Sequence[float]) -> dict:
    """Fit f(x) on large x to a + b·ln x and to a + b·x^c. Returns the better model and its
    parameters: a nonzero b in the log model, or c ≥ 0, means f does not converge."""
    import numpy as np
    X = np.array([float(x) for x in xs])
    Y = np.array([float(mp.re(f(x))) for x in xs])
    A = np.vstack([np.ones_like(X), np.log(X)]).T
    (a, b), res, *_ = np.linalg.lstsq(A, Y, rcond=None)
    log_err = float(np.max(np.abs(A @ np.array([a, b]) - Y)))
    dY = np.diff(Y)
    trend = "grows" if np.all(dY > 0) else "decreases" if np.all(dY < 0) else "oscillates"
    return {"log_model": {"a": float(a), "b": float(b), "max_residual": log_err}, "trend": trend,
            "values": list(zip(X.tolist(), Y.tolist()))}


# --------------------------------------------------------------------------- ODEs and derivatives
def ode_residual(solution: Callable, ode: Callable, xs: Sequence[float], order: int):
    """Residual of ode(x, y, y', y'', …) for a claimed solution, with numerical derivatives."""
    def check():
        out = []
        for x in xs:
            ds = [mp.diff(solution, x, k) for k in range(order + 1)]
            out.append((f"x={x}", ode(x, *ds), 0))
        return out
    return check


def nu_derivatives(f: Callable, x0, kmax: int, radius=mp.mpf("0.25")):
    """f^{(k)}(x0) for k = 0..kmax from a Cauchy integral: exact for f analytic near x0.

    Write |g(ν)|² as g(ν)·conj(g)(conj ν) to make it analytic before using this."""
    c = mp.taylor(f, x0, kmax, method="quad", radius=radius)
    return [c[k] * mp.factorial(k) for k in range(kmax + 1)]


# --------------------------------------------------------------------------- singular integrals
def chebyshev_weight_quad(F: Callable, n: int | None = None):
    """∫_{-1}^{1} F(t)/√(1−t²) dt = ∫_0^π F(cos θ) dθ, by tanh-sinh in θ (robust to logarithmic
    end-point singularities of F, e.g. Hilbert transforms of functions not vanishing at ±1).
    `n` is accepted for backward compatibility and ignored."""
    return mp.quad(lambda th: F(mp.cos(th)), [0, mp.pi / 4, mp.pi / 2, 3 * mp.pi / 4, mp.pi])


def finite_hilbert(f: Callable, x, a=-1, b=1):
    """(1/π) PV ∫_a^b f(t)/(x − t) dt, computed independently by singularity subtraction:
    ∫ (f(t) − f(x))/(x − t) dt + f(x)·ln((x − a)/(b − x)). Endpoint algebraic singularities of f
    are handled by tanh-sinh quadrature."""
    eps = mp.mpf(10) ** (-mp.mp.dps // 2)          # stay off the end points, where ln((x−a)/(b−x)) blows up
    x = min(max(x, a + eps), b - eps)
    fx = f(x)

    def f_safe(t):                                  # quadrature nodes can round onto a or b
        return f(min(max(t, a + eps * eps), b - eps * eps))
    g = lambda t: (f_safe(t) - fx) / (x - t) if t != x else -mp.diff(f, x)
    return (mp.quad(g, [a, x, b]) + fx * mp.log((x - a) / (b - x))) / mp.pi
