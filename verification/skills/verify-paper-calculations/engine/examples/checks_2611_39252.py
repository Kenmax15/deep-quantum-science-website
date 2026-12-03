"""paperverify checks for arXiv:2611.39252 (Serry & Peterson, The Airfoil Equation Beyond Zero Thickness)."""
import mpmath as mp, sympy as sp
from paperverify import Claim, run, save
from paperverify.checks import symbolic_identity, numeric_identity, finite_hilbert, chebyshev_weight_quad, converged
mp.mp.dps = 25
H = finite_hilbert
r = lambda t: mp.sqrt((1 - t) / (1 + t))
rinv = lambda t: mp.sqrt((1 + t) / (1 - t))
w = lambda t: mp.sqrt(1 - t * t)
W = lambda z: mp.sqrt(z - 1) * mp.sqrt(z + 1)
K = lambda z: (z - 1) / W(z)
ZETAS = [mp.mpc(1.6, 0.3), mp.mpc(-0.4, 0.8), mp.mpc(0.2, -1.5), mp.mpc(-2.5, 0.1)]
ETAS = [-0.83, -0.2, 0.35, 0.9]
pts = lambda: [(z, e) for z in ZETAS for e in ETAS]

M, al = sp.symbols('M alpha', positive=True)
A = 1 - M**2 * sp.cos(al)**2; C = M**2 * sp.sin(al) * sp.cos(al); D = 1 - M**2 * sp.sin(al)**2
beta = sp.sqrt(1 - M**2)

def Phi(nu, z, e):
    return mp.fsum((-1)**k * mp.diff(K, z, k) / (mp.factorial(k) * (z - e)**(nu - k)) for k in range(nu))
def Omega(nu, z, e):
    return (-1 if nu == 1 else 0) + mp.fsum((-1)**k * mp.diff(W, z, k) / (mp.factorial(k) * (z - e)**(nu - k)) for k in range(nu))

def thin_CN():
    """Thin flat plate: d = 2U sinα·b/(a²+b²)·r (from Eq. 23 and H r = 1), n = 0, C_N = ∫ΔCp dt by quadrature."""
    out = []
    for Mv, av in [(0.3, 0.05), (0.6, 0.12), (0.75, 0.3)]:
        Av, Cv, Dv = 1 - Mv**2 * mp.cos(av)**2, Mv**2 * mp.sin(av) * mp.cos(av), 1 - Mv**2 * mp.sin(av)**2
        a, b = Cv / Dv, mp.sqrt(1 - Mv**2) / Dv
        U = 1
        d = lambda eta: 2 * U * mp.sin(av) * b / (a * a + b * b) * r(eta)
        CN_quad = mp.quad(lambda eta: (2 / U) * mp.cos(av) * d(eta) * mp.mpf(1) / 2, [-1, 1])   # dt = dη/2
        CN_Q = 2 * mp.pi * b / (a * a + b * b) * mp.sin(av) * mp.cos(av)                           # Eqs. 73 + 75
        out.append((f"M={Mv}, α={av}", CN_Q, CN_quad))
    return out

def isometry(dps_list=(20, 30)):
    """Y-norms of f and Hf. For f vanishing like w at ±1, Hf is smooth and is computed by PV
    quadrature (converged in precision). For f = 1, Hf has log end-point singularities; there the
    textbook closed form H1 = (1/π) ln((1+η)/(1−η)) is used, itself cross-checked against PV
    quadrature at interior points."""
    fs = {"w(1+η+η²)": lambda t: w(t) * (1 + t + t * t), "w·e^η": lambda t: w(t) * mp.exp(t),
          "w·η³cos η": lambda t: w(t) * t**3 * mp.cos(t)}
    out = []
    for name, f in fs.items():
        def norm_H(dps):
            with mp.workdps(dps):
                return mp.sqrt(chebyshev_weight_quad(lambda t: H(f, t)**2))
        nH, err = converged(norm_H, dps_list, tol=1e-9)
        nf = mp.sqrt(chebyshev_weight_quad(lambda t: f(t)**2))
        out.append((f"f={name}", nH, nf))
    H1 = lambda t: mp.log((1 + t) / (1 - t)) / mp.pi
    for e in (-0.9, 0.2, 0.7):                       # validate the closed form first
        if abs(H1(e) - H(lambda t: mp.mpf(1), e)) > 1e-15:
            raise RuntimeError("closed form of H1 disagrees with PV quadrature")
    out.append(("f=1 (closed-form H1)", mp.sqrt(mp.quad(lambda th: (2 * mp.log(mp.cot(th / 2)) / mp.pi)**2, [0, mp.pi / 2, mp.pi])), mp.sqrt(mp.pi)))
    return out

def inverse():
    out = []
    for name, g in {"η²": lambda t: t * t, "cos η": mp.cos}.items():
        Hinv = lambda t: -r(t) * H(lambda s: g(s) * rinv(s), t)
        for e in (-0.5, 0.3):
            out.append((f"g={name}, η={e}", H(Hinv, e), g(e)))
    return out

CLAIMS = [
    Claim("coeff_beta", "Eq. (14)", r"$A_\alpha D_\alpha-C_\alpha^2=\beta^2$", symbolic_identity(A * D - C**2, beta**2), kind="symbolic",
          reference="SymPy simplification"),
    Claim("H_r", "Eq. (131)", r"$\mathcal H r=1$", numeric_identity(lambda e: H(r, e), lambda e: 1, points=ETAS),
          rtol=1e-12, atol=1e-14, reference="principal-value quadrature (singularity subtraction)"),
    Claim("H_r_pole", "Eq. (131)", r"$\mathcal H\frac{r}{\zeta-\eta}=\frac{K(\zeta)}{\zeta-\eta}$",
          numeric_identity(lambda z, e: H(lambda t: r(t) / (z - t), e), lambda z, e: K(z) / (z - e), points=pts()),
          rtol=1e-12, atol=1e-14, reference="principal-value quadrature"),
    Claim("H_w_pole", "Eq. (131)", r"$\mathcal H\frac{w}{\zeta-\eta}=-1+\frac{W(\zeta)}{\zeta-\eta}$",
          numeric_identity(lambda z, e: H(lambda t: w(t) / (z - t), e), lambda z, e: -1 + W(z) / (z - e), points=pts()),
          rtol=1e-12, atol=1e-14, reference="principal-value quadrature"),
    Claim("H_confluent", "Eqs. (138)–(139)", r"$\mathcal H\frac{r}{(\zeta-\eta)^\nu}=\Phi_\nu$, $\mathcal H\frac{w}{(\zeta-\eta)^\nu}=\Omega_\nu$, $\nu=2,3$",
          lambda: [(f"ν={nu}, ζ={complex(z):.2g}, η={e}", H(lambda t: f(t) / (z - t)**nu, e), G(nu, z, e))
                   for nu in (2, 3) for z in ZETAS[:2] for e in ETAS[:2] for f, G in ((r, Phi), (w, Omega))],
          rtol=1e-10, atol=1e-12, reference="principal-value quadrature"),
    Claim("H_inverse", "Eq. (148)", r"$\mathcal H^{-1}g=-r\,\mathcal H[g/r]$", inverse, rtol=1e-8, atol=1e-10,
          reference="nested principal-value quadrature: H applied to the claimed inverse"),
    Claim("Y_isometry", "Eq. (182)", r"$\|\mathcal Hf\|_Y=\|f\|_Y$", isometry, rtol=1e-8, atol=1e-10,
          reference="quadrature of the Y norms of f and of its Hilbert transform"),
    Claim("divergence_quadratic", "Eq. (126)", r"$U_D^4+M_0^2U_0^2U_D^2-U_0^4=0$ from $U_D^2=U_0^2\beta$",
          (lambda U0, M0, UD: symbolic_identity(UD**4 - U0**4 * (1 - M0**2 * UD**2 / U0**2), UD**4 + M0**2 * U0**2 * UD**2 - U0**4))(*sp.symbols('U_0 M_0 U_D', positive=True)),
          kind="symbolic", reference="SymPy: square U_D² = U_0²β with M = M_0 U_D/U_0"),
    Claim("thin_CN", "Eqs. (23), (73), (75)", r"thin plate: $C_N$ from $\boldsymbol Q_N^0$ equals $\int\Delta C_p\,dt$", thin_CN,
          rtol=1e-12, atol=1e-14, reference="quadrature of the thin-plate pressure jump"),
    Claim("prandtl_glauert", "Eqs. (73), (75)", r"small $\alpha$: $C_N\to 2\pi\alpha/\beta$ (Prandtl–Glauert)",
          lambda: [("leading term in α", float(sp.limit((2 * sp.pi * (beta / D) / ((C / D)**2 + (beta / D)**2) * sp.sin(al) * sp.cos(al)) / al, al, 0).subs(M, sp.Rational(1, 2))),
                    float((2 * sp.pi / beta).subs(M, sp.Rational(1, 2))))], kind="symbolic",
          reference="classical Prandtl–Glauert thin-airfoil result"),
    Claim("naca_closed_te", "Eq. (143)", r"NACA thickness closes at the trailing edge, $z_t(1)=0$",
          lambda: [("Σ coefficients", 0.2969 - 0.1260 - 0.3516 + 0.2843 - 0.1036, 0.0)], rtol=0, atol=1e-12,
          reference="arithmetic of the printed coefficients"),
]

if __name__ == "__main__":
    res = run(CLAIMS)
    save(res, "results.json", meta={"paper": "arXiv:2611.39252"})
