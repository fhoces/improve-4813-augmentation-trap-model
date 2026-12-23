"""Figure 1 redrawn: our curves as lines, the readings of the authors' curves as dots.

    python3 code/draw.py out/figure_readings.tsv output/figure1.png
"""
import csv, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from run_figures import fig1, fig1_band

a = np.linspace(0, 2, 201)
ours = np.array([fig1(x) for x in a])
rows = [r for r in csv.DictReader(open(sys.argv[1]), delimiter="\t") if r["panel"] == "fig1" and r["x"]]
fig, ax = plt.subplots(figsize=(7, 4.4))
ax.axvspan(*fig1_band(), color="#e9c7ab", alpha=0.35, lw=0)
ax.axhline(0, color="0.5", lw=0.7)
for i, (key, label, c) in enumerate((("lifetime", "Lifetime discounted output", "#457a61"), ("long-run", "Long-run output", "#336b85"))):
    ax.plot(a, ours[:, i], color=c, lw=1.6, label=label + ", our code")
    p = [(float(r["x"]), float(r["value"])) for r in rows if r["curve"].startswith(key)]
    ax.plot(*zip(*p), "o", ms=4, mfc="white", mec=c, label=label + ", authors' figure")
ax.set(xlim=(0, 2), xlabel="Skill-independent AI gain, alpha", ylabel="Change from no AI (%)")
ax.legend(frameon=False, fontsize=8)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig(sys.argv[2], dpi=160)
