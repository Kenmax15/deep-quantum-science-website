"""The Deep Quantum Science mark: adiabatic energies of the three-level Landau-Zener problem.

H(t) = [[2+t, g, 0], [g, 0, g], [0, g, 2-t]], g = 0.5: the diabatic levels |1> (2+t), |2> (0) and |3> (2-t)
cross at t = -2, 0, 2; the adiabatic levels E1 < E2 < E3 avoid them. The ball is the state of the system,
riding E2 just before the first avoided crossing.  Run it to print the path data used by tools/build_site.py.
"""
import numpy as np

G, T0, T1, E0, E1 = 0.5, -4.6, 4.6, -3.4, 7.4


def xy(t, e):
    return 7 + (t - T0) / (T1 - T0) * 86, 93 - (e - E0) / (E1 - E0) * 86


def paths():
    ts = np.linspace(T0, T1, 93)
    ev = np.array([np.linalg.eigvalsh([[2 + t, G, 0], [G, 0, G], [0, G, 2 - t]]) for t in ts])
    lev = ['M' + ' L'.join('%.1f,%.1f' % xy(t, e) for t, e in zip(ts, ev[:, k])) for k in range(3)]
    dia = ' '.join('M%.1f,%.1f L%.1f,%.1f' % (*xy(T0, f(T0)), *xy(T1, f(T1))) for f in (lambda t: 2 + t, lambda t: 0 * t, lambda t: 2 - t))
    tb = -2.7
    eb = np.linalg.eigvalsh([[2 + tb, G, 0], [G, 0, G], [0, G, 2 - tb]])[1]
    return lev, dia, xy(tb, eb)


if __name__ == '__main__':
    lev, dia, ball = paths()
    print('LEVELS =', lev); print('DIABATIC =', repr(dia)); print('BALL = (%.1f, %.1f)' % ball)
