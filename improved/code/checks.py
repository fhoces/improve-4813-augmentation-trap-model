"""Tests of the code, the test of Proposition 1, and the comparison with the authors' curves.

    python3 code/checks.py output/comparison.tsv
"""
import csv, sys
import numpy as np
from model import Params, SolverA, output, thresholds, stationary, path_b
from run_figures import fig1, fig7_solver, fig7_threshold, TOOLS, COMMON, tool_path, usage_and_slope
from model import lemma

results = []


def say(name, ok, text):
    results.append((name, ok))
    print(f"{'passed' if ok else 'FAILED'}  {name}: {text}")


print("== Tests of the code ==")
# 1. Figure 1 from the formulas of Section 3 against solver A
gap = 0
for alpha in np.linspace(0, 2, 41):
    m = Params(alpha, 1, 1, **COMMON)
    u = np.clip((alpha - thresholds(m)["a0"]) / 2, 0, 1)
    gap = max(gap, abs(fig1(alpha)[0] - 100 * u * u), abs(fig1(alpha)[1] - 100 * (u * (alpha - 1 - u))))
say("T1", gap < 0.01, f"Figure 1, solver A against the paper's formulas, 41 values of alpha: largest gap {gap:.1e} points")

# 2. Best constant usage found by trying 2,001 values and adding up output over time (beta = 1)
t = np.arange(0, 400.005, 0.01)
w = np.exp(-0.1 * t); w[0] /= 2; w[-1] /= 2
gap = 0
for alpha in (0.5, 0.9, 1.2, 1.6, 2.0):
    m = Params(alpha, 1, 1, **COMMON)
    us = np.linspace(0, 1, 2001)
    disc_decay = np.sum(w * np.exp(-0.25 * t)) * 0.01
    disc_one = np.sum(w) * 0.01
    # skill under constant usage u from S = 1 is 1 - u + u exp(-kappa t)
    total = us * disc_decay + (1 - us + alpha * us - us ** 2) * disc_one
    gap = max(gap, abs(100 * (total.max() / disc_one - 1) - fig1(alpha)[0]))
say("T2", gap < 0.02, f"Figure 1, solver A against the best constant usage by trial: largest gap {gap:.1e} points")

# 3. paths: solver A against the appendix formulas
gap = 0
for name in TOOLS:
    for S0 in (1.0, 0.0):
        tt, S, u, y = tool_path(name, S0)
        b = path_b(Params(*TOOLS[name], 0.10, **COMMON), S0, tt)
        gap = max(gap, max(np.max(np.abs(p - q)) for p, q in zip((S, u, y), b)))
say("T3", gap < 0.01, f"Figures 4 and 5, solver A against the appendix formulas, 12 paths: largest gap {gap:.4f}")

# 4. usage rule and marginal value of skill against the lemma
gap = 0
for beta in (0.5, 1.0, 1.5):
    m, s, mid, slope = usage_and_slope(beta)
    q = lemma(m)
    i = slice(20, -20)
    gap = max(gap, np.max(np.abs(s.u - q["u0"] - q["u1"] * s.S)[i]), np.max(np.abs(slope - 2 * q["a"] * mid - q["b"])[i]))
say("T4", gap < 0.01, f"Figure 2, solver A against the lemma: largest gap {gap:.4f}")

# 5. grid
a, b = fig7_solver(2000), fig7_solver(4000)
pa, pb = a.path(1.7, 90)[1], b.path(1.7, 90)[1]
T = stationary(a.m)["T"]
say("T5", np.max(np.abs(pa - pb)) < 0.02, f"Figure 7, skill from 1.7, grid of 2,000 against 4,000: largest gap {np.max(np.abs(pa - pb)):.4f} (scale 0 to 5)")
say("T6", abs(fig7_threshold(a)[0] - T) < 0.01 and fig7_threshold(a)[1] == 1,
    f"threshold T: solver A {fig7_threshold(a)[0]:.4f}, formula {T:.4f}, printed 2.14; skill changes direction at one level only")

print("\n== The match rule (fixed before the first run) ==")
rows = list(csv.DictReader(open(sys.argv[1]), delimiter="\t"))


def close(r, small, tol):
    x, y = float(r["authors"]), float(r["ours"])
    return abs(y - x) <= tol if abs(x) < small else abs(y - x) <= 0.04 * abs(x)


for name, key in (("M1", "lifetime"), ("M2", "long-run")):
    rr = [r for r in rows if r["panel"] == "fig1" and r["curve"].startswith(key)]
    ok = [close(r, 2.5, 0.1) for r in rr]
    print("   ", "; ".join(f"alpha {r['x']}: {float(r['authors']):.2f} / {float(r['ours']):.2f}" for r in rr))
    say(name, all(ok), f"Figure 1, {rr[0]['curve']} (authors / ours): {sum(ok)} of {len(ok)}, largest gap "
        f"{max(abs(float(r['authors']) - float(r['ours'])) for r in rr):.3f} points")
rr = [r for r in rows if "band" in r["curve"]]
say("M3", all(close(r, 0, 0) for r in rr), "band (authors / ours): " + "; ".join(f"{float(r['authors']):.4f} / {float(r['ours']):.4f}" for r in rr))

rng = np.random.default_rng(4813)
bad = inside = below = above = full = 0
for _ in range(200):
    d, k, g, B = np.exp(rng.uniform(np.log([.02, .02, .05, .5]), np.log([1, 1, 3, 5])))
    th = thresholds(Params(0, 1, g, k, d, B))
    top = min(th["a1"], th["a2"])

    def both(alpha):
        m = Params(alpha, 1.0, g, k, d, B)
        s = SolverA(m)
        S, u = s.long_run(B)
        return (s.V[-1] * d / B - 1), output(m, S, u) / B - 1, u
    for f in (0.1, 0.3, 0.5, 0.7, 0.9):
        life, long_, u = both(th["a0"] + f * (top - th["a0"]))
        inside += 1
        bad += not (life > 0 and long_ < 0)
    life, long_, u = both(0.98 * th["a0"])
    below += 1
    bad += not (u < 1e-9 and abs(life) < 1e-9)
    if 1.02 * th["a1"] < th["a2"]:
        above += 1
        bad += not both(1.02 * th["a1"])[1] > 0
    full += th["a2"] < th["a1"]
say("M4", bad == 0, f"Proposition 1 at 200 random sets: {inside} points inside, {below} below, {above} above; {bad} against it "
    f"(the full-use bound is the smaller one in {full} sets)")

print("\n== Beside the rule: the other figures ==")
for p in ("fig2a", "fig2b", "fig3", "fig4a", "fig4b", "fig4c", "fig5a", "fig5b", "fig5c", "fig6", "fig7"):
    rr = [r for r in rows if r["panel"] == p]
    ok = [close(r, 0.25, 0.01) for r in rr]
    print(f"    {p}: {sum(ok)} of {len(ok)} points, largest gap {max(abs(float(r['authors']) - float(r['ours'])) for r in rr):.4f}")
r = [r for r in rows if "break-even" in r["curve"]][0]
print(f"    start of the trap (printed 0.18): dot {float(r['authors']):.4f}, ours {float(r['ours']):.4f}")

print("\n== Can the rule fail? The same rule with one parameter of Figure 1 changed by a tenth ==")
base = [r for r in rows if r["panel"] == "fig1" and r["x"]]
for label, ch in (("kappa 0.275", dict(kappa=.275)), ("delta 0.11", dict(delta=.11)), ("gamma 1.1", dict(gamma=1.1))):
    par = dict(gamma=1.0, kappa=.25, delta=.1); par.update(ch)
    n = 0
    for r in base:
        m = Params(float(r["x"]), 1.0, **par)
        s = SolverA(m); S, u = s.long_run(1.0)
        v = 100 * (s.V[-1] * par["delta"] - 1) if r["curve"].startswith("life") else 100 * (output(m, S, u) - 1)
        n += close(dict(authors=r["authors"], ours=v), 2.5, 0.1)
    print(f"    {label}: {n} of {len(base)} points pass")

print("\nTests:", "all passed" if all(ok for n, ok in results if n[0] == "T") else "FAILED",
      "| Match rule:", "holds" if all(ok for n, ok in results if n[0] == "M") else "does not hold")
