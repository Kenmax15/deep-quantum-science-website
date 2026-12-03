"""paperverify checks for arXiv:2611.41911 (W. Chung, Quantum limits of adiabatic drift filtering)."""
import mpmath as mp, sympy as sp
from scipy import constants as K
from paperverify import Claim, run, save
from paperverify.checks import symbolic_identity, converged
mp.mp.dps = 30

# ---- CODATA constants (SI) and the reference configuration of the paper
e, me, c, hbar, eps0, kB, alpha = (K.e, K.m_e, K.c, K.hbar, K.epsilon_0, K.k, K.alpha)
mc2_eV = me * c**2 / e
T0_eV, lam, B1 = 18.6e3, 0.07, 1.0
g0 = 1 + T0_eV / mc2_eV
kap_rel = (g0 + 1) / (2 * g0)
p0 = mp.sqrt(T0_eV * (T0_eV + 2 * mc2_eV)) * e / c            # SI momentum
meV = 1e-3 * e
hw = lambda B: hbar * e * B / me                                # ħω_c0 (J)
lB = lambda B: mp.sqrt(hbar / (e * B))

# ---- symbols
E_, B0, L, m, cc, h, ep, g, T, ct, P, s_, FP = sp.symbols('e B_0 lambda m c hbar epsilon_0 gamma_0 T cot P s F_P', positive=True)
x, y, z, V0, mu = sp.symbols('x y z V_0 mu', real=True)

# independent derivation of E_rad: P_0 λ / (3 v_z), balanced E×B speed v_z = κ_rel T cot/(e B0 λ), p⊥² = m T (γ0+1)
P0_sym = E_**4 * B0**2 * (m * T * (g + 1)) / (6 * sp.pi * ep * m**4 * cc**3)
vz_sym = (g + 1) / (2 * g) * T * ct / (E_ * B0 * L)
Erad_sym = P0_sym * L / (3 * vz_sym)
Erad_paper = E_**5 * B0**3 * L**2 * g / (9 * sp.pi * ep * m**3 * cc**3 * ct)

def Erad(B, cot=1):  # SI joules, from the independent integral
    P0 = e**4 * B**2 * p0**2 / (6 * mp.pi * eps0 * me**4 * c**3)
    vz = kap_rel * T0_eV * cot / (B * lam)
    return P0 * lam / (3 * vz)

def c_gamma():
    """4∫_0^∞ e^{-4u} γ0/γ(u)·(1/γ0)... photon quantum ħeB/(γm) relative to ħeB0/m; p⊥² ∝ e^{-u}."""
    gam = lambda u: mp.sqrt(1 + (g0**2 - 1) * mp.exp(-u))
    return 4 * mp.quad(lambda u: mp.exp(-4 * u) / gam(u), [0, 2, mp.inf])

def sigma_rad(B, cot=1, cg=1):
    return mp.sqrt(0.75 * hw(B) * Erad(B, cot) * cg)

def sigma_ent(B, cot=1):
    return T0_eV * e * cot / lam * lB(B) / mp.sqrt(2)

def optimum(cot):
    f = lambda B: sigma_ent(B, cot)**2 + sigma_rad(B, cot)**2
    Bopt = mp.findroot(lambda B: mp.diff(f, B), 2.5 * cot**0.6)
    return Bopt, mp.sqrt(f(Bopt))

def schott_n(n, beta):
    return n * (2 * beta**2 * mp.besselj(2 * n, 2 * n * beta, 1) - (1 - beta**2) * mp.quad(lambda t: mp.besselj(2 * n, t), [0, 2 * n * beta]))

def schott_ratio(beta):
    """P_2/P_1 for circular motion, exact Schott harmonics: P_n ∝ n²[2β² J'_{2n}(2nβ) − (1−β²)∫_0^{2nβ} J_{2n}]"""
    Pn = lambda n: n * (2 * beta**2 * mp.besselj(2 * n, 2 * n * beta, 1) - (1 - beta**2) * mp.quad(lambda t: mp.besselj(2 * n, t), [0, 2 * n * beta]))
    return Pn(2) / Pn(1)

def ll_small_beta(n, beta):
    """Landau–Lifshitz §74, β ≪ 1: P_n ∝ (n+1) n^{2n+1} β^{2n} / (2n+1)!"""
    return (n + 1) * mp.mpf(n)**(2 * n + 1) * beta**(2 * n) / mp.factorial(2 * n + 1)

def drift_ode():
    """Guiding-centre drift in the x=0 plane, v = b̂×∇D/(qB), D = μB + qφ (q = −e), integrated numerically
    and compared with the closed form (4). Units: λ = 1, e = 1, B0 = 1, V0 = 1."""
    out = []
    for y0, dT in ((0.3, 0.02), (0.6, -0.05), (1.0, 0.1)):
        Tp0 = mp.sin(y0) + dT
        mu_ = Tp0                                   # μ B0 = T⊥0 at z = 0
        D = lambda yy, zz: mu_ * mp.exp(-zz) - mp.sin(yy) * mp.exp(-zz)   # q φ with q = −1
        def rhs(t, u):
            yy, zz = u
            Bz = mp.exp(-zz)
            dDy = mp.diff(lambda a: D(a, zz), yy); dDz = mp.diff(lambda a: D(yy, a), zz)
            return [-dDz / (-1 * Bz), dDy / (-1 * Bz)]
        sol = mp.odefun(rhs, 0, [mp.mpf(y0), mp.mpf(0)], tol=mp.mpf(10)**-20)
        for t in (0.5, 1.0, 1.5):
            yy, zz = sol(t)
            out.append((f"y0={y0}, ΔT={dT}, t={t}", mp.sin(yy), mp.sin(y0) - dT * (mp.exp(zz) - 1)))
    return out

phi = V0 * sp.sin(y / L) * sp.exp(-z / L)
Bv = sp.Matrix([B0 * sp.cos(x / L), 0, -B0 * sp.sin(x / L)]) * sp.exp(-z / L)
X = (x, y, z)
div = sum(sp.diff(Bv[i], X[i]) for i in range(3))
curl = sp.Matrix([sp.diff(Bv[2], y) - sp.diff(Bv[1], z), sp.diff(Bv[0], z) - sp.diff(Bv[2], x), sp.diff(Bv[1], x) - sp.diff(Bv[0], y)])
lap = sum(sp.diff(phi, X[i], 2) for i in range(3))

a_sym = h * T**2 * ct**2 / (2 * E_ * L**2)
b_sym = sp.Rational(3, 4) * h * E_ * B0 / m * Erad_paper / B0**4
Bopt_paper = (3 * sp.pi * ep * m**4 * cc**3 * T**2 * ct**3 / (2 * g * E_**7 * L**4))**sp.Rational(1, 5)

def opt_algebra():
    Bs = sp.symbols('B', positive=True)
    a, b = a_sym, b_sym
    Bst = (a / (4 * b))**sp.Rational(1, 5)
    tot = lambda B: a / B + b * B**4
    return [("B_opt", float(sp.simplify(Bst / Bopt_paper)), 1.0),
            ("σ_min²/σ_ent²(B_opt)", float(sp.simplify(tot(Bst) / (a / Bst))), 1.25),
            ("σ_rad²/σ_ent² at optimum", float(sp.simplify(b * Bst**4 / (a / Bst))), 0.25),
            ("crossing field / B_opt", float(sp.simplify((a / b)**sp.Rational(1, 5) / Bst)), 4**0.2)]

def exponents():
    a, b = s_**2 * a_sym, FP * b_sym           # squeezing s on δy0, Purcell F_P on the emission
    Bst = (a / (4 * b))**sp.Rational(1, 5)
    smin = sp.sqrt(sp.Rational(5, 4) * a / Bst)
    out = []
    claimed = {"B": {T: sp.Rational(2, 5), L: -sp.Rational(4, 5), ct: sp.Rational(3, 5), g: -sp.Rational(1, 5), FP: -sp.Rational(1, 5), s_: sp.Rational(2, 5)},
               "σ": {T: sp.Rational(4, 5), L: -sp.Rational(3, 5), ct: sp.Rational(7, 10), g: sp.Rational(1, 10), FP: sp.Rational(1, 10), s_: sp.Rational(4, 5)}}
    for nm, expr in (("B", Bst), ("σ", smin)):
        for v, k in claimed[nm].items():
            got = sp.simplify(v * sp.diff(sp.log(expr), v))
            out.append((f"{nm}_opt exponent of {v}", float(got), float(k)))
    return out

def thermal_R(xv):
    return 1 + 8 / xv**4 * mp.quad(lambda w: w**3 / mp.expm1(w), [0, xv])

CLAIMS = [
    Claim("vacuum", "Eq. (1)", r"$\nabla\cdot\mathbf B=0,\ \nabla\times\mathbf B=0,\ \nabla^2\phi=0,\ |\mathbf B|=B_0e^{-z/\lambda}$",
          lambda: [("div B", float(sp.simplify(div)), 0.0)] + [(f"curl B_{i}", float(sp.simplify(curl[i])), 0.0) for i in range(3)]
          + [("Δφ", float(sp.simplify(lap)), 0.0), ("|B|²−B0²e^{-2z/λ}", float(sp.simplify(Bv.dot(Bv) - B0**2 * sp.exp(-2 * z / L))), 0.0)],
          kind="symbolic", reference="SymPy"),
    Claim("offbalance", "Eq. (4)", r"closed form $\sin(y/\lambda)=\sin(y_0/\lambda)-\frac{\Delta T_\perp}{eV_0}(e^{z/\lambda}-1)$",
          drift_ode, rtol=1e-12, atol=1e-14, reference="numerical integration of the guiding-centre drift equations"),
    Claim("quant_balance", "Eq. (8)", r"$\hbar\omega_{c0}/e\approx0.12$ mV at 1 T", lambda: [("ħω/e [mV]", hw(1) / e * 1e3, 0.12)],
          rtol=0.05, atol=0, reference="CODATA 2018 via scipy.constants; tolerance = printed precision"),
    Claim("sigma_ent", "Eq. (9)", r"$\sigma_{\rm ent}\approx4.8$ meV$\cdot\cot$ (1 T, 7 cm, 18.6 keV); $\approx$40 Landau quanta",
          lambda: [("σ_ent [meV]", sigma_ent(1) / meV, 4.8), ("σ_ent/ħω_c0", sigma_ent(1) / hw(1), 40)], rtol=0.05, atol=0,
          reference="CODATA; tolerance = printed precision"),
    Claim("larmor", "Eq. (10)", r"$P=e^4B^2p_\perp^2/(6\pi\epsilon_0m^4c^3)$ (Liénard, circular orbit); $P_0=7.34$ keV/s",
          lambda: [("Liénard/(10)", float(sp.simplify(
              (E_**2 * g**4 * (sp.Symbol('v') * E_ * B0 / (g * m))**2 / (6 * sp.pi * ep * cc**3))
              / (E_**4 * B0**2 * (g * m * sp.Symbol('v'))**2 / (6 * sp.pi * ep * m**4 * cc**3)))), 1.0),
                   ("P0 [keV/s]", e**4 * B1**2 * p0**2 / (6 * mp.pi * eps0 * me**4 * c**3) / e / 1e3, 7.34)],
          rtol=2e-3, atol=0, reference="Liénard formula P = e²γ⁴a²/(6πε₀c³), a = vω, ω = eB/γm; CODATA"),
    Claim("erad", "Eq. (11)", r"$E_{\rm rad}=\int P\,dz/v_z$ equals the boxed closed form", symbolic_identity(Erad_sym, Erad_paper),
          kind="symbolic", reference="integral of Eq. (10) at the balanced E×B speed with relativistic balance κ_rel"),
    Claim("rungs", "Eq. (12)", r"dimensionless form; $\approx$6 quanta $=0.66$ meV at 1 T, 0.65 eV at 10 T",
          lambda: [("(12)/(11)", float(sp.simplify(
              (sp.Rational(4, 9) * E_**2 / (4 * sp.pi * ep * h * cc) * g * (L * m * cc / h)**2 * (h * E_ * B0 / m / (m * cc**2))**2 / ct)
              / (Erad_paper / (h * E_ * B0 / m)))), 1.0),
                   ("E_rad(1 T) [meV]", Erad(1) / meV, 0.66), ("E_rad(10 T) [eV]", Erad(10) / e, 0.65)],
          rtol=0.01, atol=0, reference="SymPy with α = e²/4πε₀ħc; CODATA"),
    Claim("variance", "Eq. (13)", r"$\int\hbar\omega\,dE_{\rm rad}=\frac34\hbar\omega_{c0}E_{\rm rad}c_\gamma$, $c_\gamma=0.9717$, $\sigma_{\rm rad}=0.235$ meV",
          lambda: [("3/4 factor", mp.quad(lambda u: mp.exp(-u) * mp.exp(-3 * u), [0, mp.inf]) / mp.quad(lambda u: mp.exp(-3 * u), [0, mp.inf]), 0.75),
                   ("c_γ", c_gamma(), 0.9717), ("σ_rad(1 T) [meV]", sigma_rad(1, 1, c_gamma()) / meV, 0.235),
                   ("σ_rad(10 T) [meV]", sigma_rad(10, 1, c_gamma()) / meV, 23.5)],
          rtol=3e-3, atol=0, reference="quadrature over the e^{-3z/λ} power profile; γ(z) from p⊥² ∝ B"),
    Claim("thermal", "Eq. (15)", r"limits $\frac{8\pi^4}{15x^4}$, $\frac{8}{3x}$; $\hbar\omega_{c0}/k_B=1.34$ K/T; +55% at 650 mK, 1 T",
          lambda: [("x⁴(R−1), x=40", (thermal_R(40) - 1) * 40**4, 8 * mp.pi**4 / 15),
                   ("x(R−1), x=1e-4", (thermal_R(mp.mpf('1e-4')) - 1) * mp.mpf('1e-4'), mp.mpf(8) / 3),
                   ("ħω/k_B [K/T]", hw(1) / kB, 1.34), ("R(650 mK)−1", thermal_R(hw(1) / (kB * 0.65)) - 1, 0.55)],
          rtol=0.01, atol=0, reference="direct quadrature of Eq. (15)"),
    Claim("harmonic", "Sec. IV B", r"second harmonic: $P_2/P_1=\frac{12}{5}\beta^2+O(\beta^4)=0.16$ at $\beta_\perp=0.26$",
          lambda: [("Schott vs LL at β=1e-3", schott_ratio(mp.mpf('1e-3')), ll_small_beta(2, mp.mpf('1e-3')) / ll_small_beta(1, mp.mpf('1e-3'))),
                   ("leading coefficient", ll_small_beta(2, 1) / ll_small_beta(1, 1), 2.4),
                   ("β⊥ at 18.6 keV", mp.sqrt(1 - 1 / g0**2), 0.26),
                   ("(12/5)β⊥²", 2.4 * (1 - 1 / g0**2), 0.16)],
          rtol=0.04, atol=0, reference="Landau–Lifshitz small-β harmonic powers; exact Schott sum cross-checked"),
    Claim("harmonic_exact", "Sec. IV B", r"exact $P_2/P_1$ at $\beta_\perp$ and second-harmonic share of the total ($0.13$)",
          lambda: (lambda bt: [("exact P2/P1", schott_ratio(bt), 0.16),
                               ("P2/Σ P_n", schott_n(2, bt) / mp.fsum(schott_n(n, bt) for n in range(1, 40)), 0.13)])(mp.sqrt(1 - 1 / g0**2)),
          rtol=0.04, atol=0, reference="exact Schott harmonic powers (sum to n = 40)"),
    Claim("tstar", "Eq. (16) text", r"$t^*=\lambda/4v_z\approx67$ ns at 1 T", lambda: [("t* [ns]", lam / (4 * kap_rel * T0_eV / (B1 * lam)) * 1e9, 67)],
          rtol=0.01, atol=0, reference="breakeven ħωP t* = σ²_rad"),
    Claim("ab", "Eq. (17)", r"$a=\hbar T^2\cot^2/2e\lambda^2$, $b$ from (9), (11), (13)",
          lambda: [("σ_ent²B0/a", float(sp.simplify((T * ct / L)**2 * (h / (E_ * B0)) / 2 * B0 / a_sym)), 1.0),
                   ("b/(12πε₀…)", float(sp.simplify(b_sym / (h * E_**6 * L**2 * g / (12 * sp.pi * ep * m**4 * cc**3 * ct)))), 1.0)],
          kind="symbolic", reference="SymPy"),
    Claim("optimum", "Eq. (18)", r"$B_{\rm opt}$, $\sigma_{\min}=\sqrt{5/4}\,\sigma_{\rm ent}$, 1:4 partition, crossing at $4^{1/5}B_{\rm opt}$",
          opt_algebra, rtol=1e-12, atol=1e-14, kind="symbolic", reference="SymPy minimisation of a/B + bB⁴"),
    Claim("optimum_numbers", "Eq. (18), Table I", r"$B_{\rm opt}=2.52$ T, $\sigma_{\min}=3.39$ meV ($\cot=1$); 5.10 T, 7.72 meV ($y_0/\lambda=0.3$)",
          lambda: (lambda o1, o3: [("B_opt(cot=1) [T]", o1[0], 2.52), ("σ_min(cot=1) [meV]", o1[1] / meV, 3.39),
                                   ("B_opt(0.3) [T]", o3[0], 5.10), ("σ_min(0.3) [meV]", o3[1] / meV, 7.72),
                                   ("cot(0.3)", mp.cot(0.3), 3.23), ("E_rad(B_opt) [meV]", Erad(o1[0]) / meV, 10.5),
                                   ("σ_rad(B_opt) [meV]", sigma_rad(o1[0]) / meV, 1.5), ("σ_ent(B_opt) [meV]", sigma_ent(o1[0]) / meV, 3.0),
                                   ("ħω(B_opt) [meV]", hw(o1[0]) / meV, 0.292)])(optimum(1), optimum(mp.cot(0.3))),
          rtol=0.02, atol=0, reference="numerical minimisation of σ²_ent + σ²_rad (c_γ → 1), CODATA"),
    Claim("exponents", "Eq. (19)", r"design-space exponents of $B_{\rm opt}$ and $\sigma_{\min}$", exponents,
          rtol=1e-12, atol=1e-14, kind="symbolic", reference="SymPy logarithmic derivatives with a → s²a, b → F_P b"),
    Claim("readings", "Sec. V", r"$2^{3/5}=1.5$; squeezing by 10: $\times6.3$ in floor, field $\times0.40$",
          lambda: [("2^{3/5}", 2**0.6, 1.5), ("10^{4/5}", 10**0.8, 6.3), ("10^{-2/5}", 10**-0.4, 0.40)], rtol=0.02, atol=0,
          reference="arithmetic"),
    Claim("Rmax", "Eq. (20)", r"$(\lambda/\rho_0)^2\approx2.3\times10^4$ at 1 T, 7 cm; $\varepsilon_0^{-2}$ idem",
          lambda: [("(λ/ρ0)²", (lam * e * B1 / p0)**2, 2.3e4)], rtol=0.02, atol=0, reference="ρ0 = p⊥/eB, CODATA"),
    Claim("morse", "Sec. III B", r"Morse spectrum: $\partial_nE$ correction $=\varepsilon_n^2/2$, anharmonic term $=(n+\frac12)\varepsilon_n^2/4$ of spacing",
          lambda: (lambda n, w: [("∂E/∂n correction / (ε²/2)", float(sp.simplify(
              (h**2 * (2 * n + 1) / (2 * m * L**2) / (h * w)) / ((2 * n + 1) * h / (m * w * L**2) / 2))), 1.0),
              ("anharmonic / ((n+½)ε²/4)", float(sp.simplify((h**2 * (n + sp.Rational(1, 2))**2 / (2 * m * L**2) / (h * w))
                                                            / ((n + sp.Rational(1, 2)) * (2 * n + 1) * h / (m * w * L**2) / 4))), 1.0)])(*sp.symbols('n omega', positive=True)),
          kind="symbolic", reference="SymPy with ε_n² = ρ_n²/λ², ρ_n² = (2n+1)ħ/(mω)"),
    Claim("rel_moment", "Sec. II D", r"$\gamma_0^2-1=7.4\%$; saturating offset $\approx0.4$ mm (Eq. (5))",
          lambda: [("γ0²−1", g0**2 - 1, 0.074), ("Δy(∞) [mm], Eq. (5)", T0_eV / (2 * mc2_eV) * lam * mp.tan(0.3) * 1e3, 0.4),
                   ("1−κ_rel (\"1.8%\")", 1 - kap_rel, 0.018)],
          rtol=0.03, atol=0, reference="μ_N/μ_r = 1/γ²; tolerance = printed precision"),
    Claim("rel_moment_63", "Sec. II D", r"\textit{63\% of the rise within the first decay length}",
          lambda: [("fraction within λ", (g0**2 / (1 + (g0**2 - 1) * mp.exp(-1)) - 1) / (g0**2 - 1), 0.63)],
          rtol=0.005, atol=0, reference="profile γ0²/γ(z)², γ(z)²−1 = (γ0²−1)e^{-z/λ}"),
    Claim("rel_moment_3l", "Sec. II D", r"\textit{7.00\% predicted rise over three decay lengths}",
          lambda: [("rise at 3λ", g0**2 / (1 + (g0**2 - 1) * mp.exp(-3)) - 1, 0.0700)],
          rtol=0.0015, atol=0, reference="profile γ0²/γ(z)²"),
]

if __name__ == "__main__":
    save(run(CLAIMS), "results.json", meta={"paper": "arXiv:2611.41911"})
