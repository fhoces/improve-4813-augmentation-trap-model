"""Figures 1 to 7 of the paper from solver A, at the points where the authors' curves were read, and as pictures.

    python3 code/run_figures.py out/figure_readings.tsv output/
"""
import csv, os, sys
import numpy as np
from model import Params, SolverA, output, stationary

COMMON = dict(kappa=0.25, delta=0.1)
TOOLS = {"I": (0.1, 1.1), "II": (0.85, 1.0), "III": (1.0, 1.0), "IV": (1.05, 1.5), "V": (1.3, 1.3), "delayed": (0.6, 2.0)}


def fig1(alpha, n=2000):
    """Percentage change from no AI: lifetime discounted output, long-run output."""
    m = Params(alpha, 1.0, 1.0, Sbar=1.0, **COMMON)
    s = SolverA(m, n)
    S, u = s.long_run(m.Sbar)
    return 100 * (s.value(m.Sbar) / (m.Sbar / m.delta) - 1), 100 * (output(m, S, u) / m.Sbar - 1)


def bisect(f, lo, hi, steps=45):
    """Point where the true-or-false function f changes; f(lo) is False and f(hi) is True."""
    assert not f(lo) and f(hi)
    for _ in range(steps):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if f(mid) else (mid, hi)
    return (lo + hi) / 2


def fig1_band(n=2000):
    adopts = bisect(lambda a: fig1(a, n)[0] > 1e-7, 0.0, 2.0)
    ends = bisect(lambda a: fig1(a, n)[1] > 0, adopts + 0.05, 2.0)
    return adopts, ends


def usage_and_slope(beta, n=2000):
    m = Params(1.3, beta, 1.0, Sbar=1.0, **COMMON)
    s = SolverA(m, n)
    mid = (s.S[1:] + s.S[:-1]) / 2
    return m, s, mid, np.diff(s.V) / np.diff(s.S)


def region(alpha, beta, n=2000):
    m = Params(alpha, beta, 0.10, Sbar=1.0, **COMMON)
    s = SolverA(m, n)
    S, u = s.long_run(m.Sbar)
    return u, output(m, S, u) - m.Sbar


def boundary(name, beta, n=2000):
    eps = 1e-6
    if name == "C0":
        return bisect(lambda a: region(a, beta, n)[0] > eps, 0.0, 1.5, 30)
    if name == "C1":
        return bisect(lambda a: region(a, beta, n)[0] > 1 - eps, 0.0, 1.5, 30)
    start = boundary("C0", beta, n) + 0.02            # B and F: the loss that follows adoption ends
    return bisect(lambda a: region(a, beta, n)[1] > 0, start, 1.5, 30)


_paths = {}


def tool_path(name, S0):
    if (name, S0) not in _paths:
        a, b = TOOLS[name]
        _paths[name, S0] = SolverA(Params(a, b, 0.10, Sbar=1.0, **COMMON)).path(S0, 20)
    return _paths[name, S0]


def fig6(dF, dW=0.05, n=2000):
    """Percentage change of the worker's lifetime output when the firm chooses usage at its own discount rate."""
    m = Params(0.8, 1.3, 1.0, 0.25, dF, 1.0)
    t, S, u, y = SolverA(m, n).path(1.0, 400, 0.02)
    w = np.exp(-dW * t)
    v = np.sum((w[1:] * y[1:] + w[:-1] * y[:-1]) / 2) * 0.02 + w[-1] * y[-1] / dW
    return 100 * (v * dW - 1)


def fig7_solver(n=2000):
    return SolverA(Params(3.85, 0.71, 1.0, 0.1, 0.1, 5.0), n)


def fig7_threshold(s):
    """Skill at which the direction of skill changes."""
    m = s.m
    f = m.Sbar * (1 - s.u) - s.S
    falls = np.where((f[:-1] < 0) & (f[1:] >= 0))[0]
    rises = np.where(f > 1e-9)[0]
    return (s.S[falls[-1]] + s.S[rises[0]]) / 2, len(falls)


def ours(rows):
    band, usage, seven, grown = None, {}, None, {}
    for r in rows:
        p, c, x = r["panel"], r["curve"], float(r["x"]) if r["x"] else None
        if p == "fig1" and x is not None:
            v = fig1(x)[0 if c.startswith("lifetime") else 1]
        elif p == "fig1":
            band = band or fig1_band()
            v = band[0 if "left" in c else 1]
        elif p in ("fig2a", "fig2b"):
            b = float(c.split("beta ")[1].split()[0])
            m, s, mid, slope = usage.setdefault(b, usage_and_slope(b))
            if c.startswith("steady"):
                v = s.long_run(1.0)[0]
            else:
                v = float(s.usage(x)) if p == "fig2a" else float(np.interp(x, mid, slope))
        elif p == "fig3":
            v = boundary(c, x)
        elif p[:4] in ("fig4", "fig5"):
            t, S, u, y = tool_path(c.split(" and ")[0], 1.0 if p[:4] == "fig4" else 0.0)
            v = float(np.interp(x, t, {"a": y, "b": S, "c": u}[p[4]]))
        elif p == "fig6":
            if x is None:
                v = bisect(lambda d: fig6(d) < 0, 0.05, 0.4, 25)
            else:
                v = fig6(x if c.startswith("firm") else 0.05)
        elif p == "fig7":
            seven = seven or fig7_solver()
            if c == "T":
                v = fig7_threshold(seven)[0]
            else:
                S0 = float(c.split("=")[1])
                if S0 not in grown:
                    grown[S0] = seven.path(S0, 90)
                v = float(np.interp(x, grown[S0][0], grown[S0][1]))
        yield r, v


if __name__ == "__main__":
    src, outdir = sys.argv[1:3]
    os.makedirs(outdir, exist_ok=True)
    rows = list(csv.DictReader(open(src), delimiter="\t"))
    with open(os.path.join(outdir, "comparison.tsv"), "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["panel", "curve", "x", "authors", "ours"])
        for r, v in ours(rows):
            w.writerow([r["panel"], r["curve"], r["x"], r["value"], f"{v:.5f}"])
    print("written", os.path.join(outdir, "comparison.tsv"))
