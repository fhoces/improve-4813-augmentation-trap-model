"""Second check, by an agent that did not write the model. It changes no default and no result.

    python3 code/second_check.py output/comparison.tsv [out/figure_curves.tsv]

1. Another solver of the worker's problem, sharing nothing with model.py: usage is chosen directly as a path over time, constant
   within short steps; skill follows Equation 3 exactly inside each step; output is Equation 1 added up with the discount factor
   of Equation 4. No value function, no grid of skill, no formula of the authors.
2. How much the readings of Figure 1 test: the match rule with one parameter changed.
3. Figure 1 at the points stored in the authors' drawing, with no reading between points (needs the second file, which
   read_figures.py makes from the authors' figure files; it is not part of this repository).
"""
import csv, sys
import numpy as np
from scipy.optimize import minimize
from scipy.signal import lfilter


def solve(alpha, beta, gamma, kappa, delta, Sbar, S0, T=60.0, n=600, starts=(0.0, 0.3, 0.7, 1.0)):
    """Best usage path found from several starting paths: value, times, skill, usage, error of the gradient."""
    h = T / n
    E, D, DT = np.exp(-kappa * h), np.exp(-delta * h * np.arange(n)), np.exp(-delta * T)
    w0, w1 = (1 - np.exp(-delta * h)) / delta, (1 - np.exp(-(delta + kappa) * h)) / (delta + kappa)

    def skill(u):
        return np.append(S0, lfilter([1.0], [1.0, -E], Sbar * (1 - u) * (1 - E), zi=[E * S0])[0])

    def loss(u):
        S = skill(u)
        x, s, c = Sbar * (1 - u), S[:-1], 1 + (beta - 1) * u      # x: skill the step tends to; c: weight of skill in Equation 1
        step = c * x * w0 + c * (s - x) * w1 + (alpha * u - gamma * u * u) * w0
        a, xa, ca = u[-1], x[-1], c[-1]                           # after T the last usage is kept for ever
        tail = DT * (ca * xa / delta + ca * (S[-1] - xa) / (delta + kappa) + (alpha * a - gamma * a * a) / delta)
        lam_T = DT * ca / (delta + kappa)                         # worth of one more unit of skill, backwards in time
        back = lfilter([1.0], [1.0, -E], (D * c * w1)[::-1], zi=[E * lam_T])[0][::-1]
        lam = np.append(back[1:], lam_T)
        g = -lam * Sbar * (1 - E) + D * ((beta - 1) * (x * w0 + (s - x) * w1) - c * Sbar * (w0 - w1) + (alpha - 2 * gamma * u) * w0)
        g[-1] += DT * (((beta - 1) * xa - ca * Sbar) / delta + ((beta - 1) * (S[-1] - xa) + ca * Sbar) / (delta + kappa)
                       + (alpha - 2 * gamma * a) / delta)
        return -(D * step).sum() - tail, -g

    u, e = np.random.default_rng(0).uniform(0.2, 0.8, n), 1e-6
    bad = 0
    for k in (n // 10, n - 1):
        v = np.zeros(n); v[k] = e
        bad = max(bad, abs((loss(u + v)[0] - loss(u - v)[0]) / (2 * e) - loss(u)[1][k]))
    runs = [minimize(loss, np.full(n, s), jac=True, bounds=[(0, 1)] * n, method="L-BFGS-B",
                     options=dict(maxiter=20000, maxfun=40000, ftol=1e-15, gtol=1e-10)) for s in starts]
    best = min(runs, key=lambda r: r.fun)
    return -best.fun, h * np.arange(n + 1), skill(best.x), best.x, bad


rows = list(csv.DictReader(open(sys.argv[1]), delimiter="\t"))
ref = {(r["panel"], r["curve"], float(r["x"])): (float(r["authors"]), float(r["ours"])) for r in rows if r["x"]}
failed = 0

print("== 1. Another solver, Equations 1, 3 and 4 only: this solver / model.py / authors' figure ==")
for alpha in (0.6, 0.8, 1.0, 1.2, 1.4, 2.0):
    J, t, S, u, bad = solve(alpha, 1, 1, .25, .1, 1, 1)
    a = u[len(u) // 2]                                            # usage halfway; skill has settled where usage stays the same
    s = 1 - a
    new = 100 * (J * .1 - 1), 100 * ((1 - a) * s + (alpha + s - a) * a - 1)
    for name, v in zip(("lifetime output change, %", "long-run output change, %"), new):
        f, m = ref["fig1", name, alpha]
        failed += abs(v - m) > 0.01 or bad > 1e-6
        print(f"    Figure 1, {name[:-3]}, alpha {alpha}: {v:.4f} / {m:.4f} / {f:.4f}")
for panel, curve, par, S0, T, n, tol in (
        ("fig4b", "IV", (1.05, 1.5, .1, .25, .1, 1), 1.0, 60, 2400, .005), ("fig5b", "delayed", (.6, 2, .1, .25, .1, 1), 0.0, 60, 2400, .005),
        ("fig7", "S0=1.0", (3.85, .71, 1, .1, .1, 5), 1.0, 180, 1800, .02), ("fig7", "S0=2.6", (3.85, .71, 1, .1, .1, 5), 2.6, 180, 1800, .02)):
    J, t, S, u, bad = solve(*par, S0, T, n)
    out = []
    for (p, c, x), (f, m) in ref.items():
        if (p, c) == (panel, curve):
            v = float(np.interp(x, t, S))
            failed += abs(v - m) > tol or bad > 1e-6
            out.append(f"t {x:g}: {v:.3f} / {m:.3f} / {f:.3f}")
    print(f"    Figure {panel[3:]}, {curve}, skill: " + "; ".join(out))
ends = [solve(3.85, .71, 1, .1, .1, 5, S0, 180, 1800)[2] for S0 in (2.10, 2.20)]
failed += not (ends[0][900] < 2.10 and ends[1][900] > 2.20)
print(f"    Figure 7, either side of T: from 2.10 skill is {ends[0][900]:.3f} at t = 90; from 2.20 it is {ends[1][900]:.3f}")

print("\n== 2. Readings of Figure 1 that pass the match rule with one parameter changed (of 24) ==")
fig1 = [r for r in rows if r["panel"] == "fig1" and r["x"]]
caught = set()
for change in (.1, -.1, .05, -.05, .02, -.02):
    line = []
    for name in ("gamma", "kappa", "delta"):
        q = dict(gamma=1.0, kappa=.25, delta=.1); q[name] *= 1 + change
        n = 0
        for i, r in enumerate(fig1):
            al, x = float(r["x"]), float(r["authors"])
            a = min(1, max(0, (al - q["kappa"] / (q["delta"] + q["kappa"])) / 2 / q["gamma"]))      # Equation 7
            y = 100 * q["gamma"] * a * a if r["curve"].startswith("life") else 100 * a * (al - 1 - q["gamma"] * a)
            ok = abs(y - x) <= .1 if abs(x) < 2.5 else abs(y - x) <= .04 * abs(x)
            n += ok
            if abs(change) == .1 and not ok:
                caught.add(i)
        line.append(f"{name} {n}")
    print(f"    {change:+.0%}: " + ", ".join(line))
never = [f"{r['curve'].split()[0]} at alpha {r['x']}" for i, r in enumerate(fig1) if i not in caught]
print(f"    Readings that pass whichever parameter moves by a tenth: {len(never)} ({'; '.join(never)})")

if len(sys.argv) > 2:
    from run_figures import fig1 as model_fig1
    print("\n== 3. Figure 1 at the points stored in the authors' drawing ==")
    for key, k in (("lifetime", 0), ("long-run", 1)):
        v = [(float(r["x"]), float(r["y"])) for r in csv.DictReader(open(sys.argv[2]), delimiter="\t")
             if r["panel"] == "fig1" and r["curve"].startswith(key)]
        gap = max(abs(model_fig1(x)[k] - y) for x, y in v)
        failed += gap > 1e-3
        print(f"    {key} output: {len(v)} points, largest gap {gap:.5f} percentage points")

print("\nSecond check:", "all agree" if not failed else f"{failed} FAILED")
