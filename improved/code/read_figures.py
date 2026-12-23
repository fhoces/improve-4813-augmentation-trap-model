"""Read the authors' curves off the vector figures in the paper's arXiv source.

The figures are PDF drawings, so the points of each line are stored as coordinates and nothing is measured by eye.
Axis ticks (position and printed label) give the scale of each panel. Uses no model and no parameter.

    python3 code/read_figures.py <folder with the figure PDFs> out/figure_readings.tsv out/figure_curves.tsv
"""
import csv, sys
import numpy as np
import fitz

src, out_points, out_curves = sys.argv[1:4]


def rgb(c):
    return tuple(round(x, 2) for x in c) if c else None


def vertices(d):
    pts = []
    for it in d["items"]:
        if it[0] == "l":
            if not pts:
                pts.append((it[1].x, it[1].y))
            pts.append((it[2].x, it[2].y))
    return np.array(pts)


def axis(d, idx, labels, horizontal):
    """Least-squares line from tick position to tick label."""
    pos = [d[i]["rect"].x0 if horizontal else d[i]["rect"].y0 for i in idx]
    slope, const = np.polyfit(pos, labels, 1)
    worst = max(abs(slope * p + const - l) for p, l in zip(pos, labels))
    return slope, const, worst


# figure file -> panels: (name, x ticks, x labels, y ticks, y labels, {curve: (drawing number, colour)}, sample x)
GREEN, BLUE, BROWN = (0.27, 0.48, 0.38), (0.20, 0.42, 0.52), (0.65, 0.37, 0.23)
R1, R2, R3, R4, R5, GREY, DARK = ((0.4, 0.4, 0.4), (0.77, 0.24, 0.17), (0.8, 0.51, 0.0), (0.0, 0.5, 0.36),
                                  (0.0, 0.43, 0.66), (0.4, 0.4, 0.4), (0.2, 0.2, 0.2))
PURPLE = (0.51, 0.32, 0.64)
T20 = [0, 5, 10, 15, 20]
PLAN = {
 "bzero_refined": [("fig1", range(3, 8), [0, .5, 1, 1.5, 2], range(8, 13), [0, 10, 20, 30, 40],
    {"lifetime output change, %": (18, GREEN), "long-run output change, %": (19, BLUE)},
    [0.2, 0.4, 0.6, 0.8, 0.9, 1.0, 1.1, 1.2, 1.4, 1.6, 1.8, 2.0])],
 "usage_skill_value": [
    ("fig2a", range(2, 7), [0, .25, .5, .75, 1], range(7, 13), [0, .1, .2, .3, .4, .5],
     {"beta 1.5": (13, GREEN), "beta 1.0": (15, BLUE), "beta 0.5": (17, BROWN)}, [0, .5, 1]),
    ("fig2b", range(22, 27), [0, .25, .5, .75, 1], range(27, 34), [2.4, 2.6, 2.8, 3.0, 3.2, 3.4, 3.6],
     {"beta 1.5": (34, GREEN), "beta 1.0": (35, BLUE), "beta 0.5": (36, BROWN)}, [0, .5, 1])],
 "ct_stacked_trajs": [
    ("fig4a", range(4, 9), T20, [10, 12, 14, 16, 18], [.75, 1, 1.5, 2, 2.5],
     {"I": (20, R1), "II": (21, R2), "III": (23, R3), "IV": (25, R4), "V": (27, R5)}, [0, 2, 5, 10, 20]),
    ("fig4b", range(34, 39), T20, [40, 42, 44, 46, 48], [0, .25, .5, .75, 1],
     {"I": (50, R1), "II": (51, R2), "IV": (52, R4), "III and V": (53, DARK)}, [0, 2, 5, 10, 20]),
    ("fig4c", range(60, 65), T20, [66, 68, 70, 72, 74], [0, .25, .5, .75, 1],
     {"I": (76, R1), "II": (77, R2), "IV": (79, R4), "III and V": (81, DARK)}, [0, 2, 5, 10, 20])],
 "ct_zero_skill_trajs": [
    ("fig5a", range(2, 7), T20, [8, 10, 12, 14, 16], [0, .3, .6, .9, 1.2],
     {"I": (17, GREY), "II": (18, R2), "III": (19, R3), "IV": (20, R4), "V": (21, R5), "delayed": (24, PURPLE)}, [0, 2, 5, 10, 20]),
    ("fig5b", range(26, 31), T20, [32, 34, 36, 38, 40], [0, .25, .5, .75, 1],
     {"I": (41, GREY), "II": (42, R2), "IV": (43, R4), "III and V": (44, DARK), "delayed": (47, PURPLE)}, [0, 2, 5, 10, 20]),
    ("fig5c", range(49, 54), T20, [55, 57, 59, 61, 63], [0, .25, .5, .75, 1],
     {"I": (64, GREY), "II": (65, R2), "IV": (66, R4), "III and V": (67, DARK), "delayed": (70, PURPLE)}, [0, 2, 5, 10, 20])],
 "trap_welfare_refined": [("fig6", range(2, 10), [.05, .1, .15, .2, .25, .3, .35, .4], range(10, 15), [-3, -2, -1, 0, 1],
    {"firm chooses, %": (19, BLUE), "worker chooses, %": (16, (0.59, 0.59, 0.59))}, [.05, .1, .15, .2, .25, .3, .35, .4])],
 "k_curve_verified": [("fig7", range(2, 8), [0, 30, 60, 90, 120, 150], range(8, 14), [0, 1, 2, 3, 4, 5],
    {"S0=0.3": (18, (0.77, 0.24, 0.17)), "S0=1.0": (19, (0.8, 0.51, 0.0)), "S0=1.7": (20, (0.73, 0.27, 0.51)),
     "S0=2.6": (21, (0.0, 0.5, 0.36)), "S0=3.6": (22, (0.0, 0.43, 0.66)), "S0=4.6": (23, (0.51, 0.32, 0.64)),
     "T": (15, (0.45, 0.48, 0.49))}, [0, 10, 20, 30, 60, 90])],
 "nomathheatmap": [("fig3", range(2, 10), [0, .2, .4, .6, .8, 1, 1.2, 1.4], range(10, 16), [1, 1.1, 1.2, 1.3, 1.4, 1.5],
    {"C0": (25, (0.19, 0.22, 0.23)), "C1": (26, (0.19, 0.22, 0.23)), "B": (27, (0.19, 0.22, 0.23)),
     "F": (28, (0.19, 0.22, 0.23))}, None)],
}

points, curves = [], []
for name, panels in PLAN.items():
    d = fitz.open(f"{src}/{name}.pdf")[0].get_drawings()
    for panel, xt, xl, yt, yl, lines, xs in panels:
        ax, bx, ex = axis(d, list(xt), xl, True)
        ay, by, ey = axis(d, list(yt), yl, False)
        print(panel, "worst tick misfit: x %.1e, y %.1e" % (ex, ey))
        for curve, (k, colour) in lines.items():
            assert rgb(d[k]["color"]) == colour, (name, k, rgb(d[k]["color"]))
            v = vertices(d[k])
            X, Y = ax * v[:, 0] + bx, ay * v[:, 1] + by
            curves += [(panel, curve, f"{a:.6f}", f"{b:.6f}") for a, b in zip(X, Y)]
            if xs is None:                      # boundaries of the region map: alpha at five values of beta
                o = np.argsort(Y)
                for b in [1.0, 1.1, 1.2, 1.3, 1.4, 1.5]:
                    if Y.min() - 1e-3 <= b <= Y.max() + 1e-3:
                        points.append((panel, curve, b, f"{np.interp(b, Y[o], X[o]):.5f}"))
            else:
                for x in xs:
                    points.append((panel, curve, x, f"{np.interp(x, X, Y):.5f}"))
        if panel == "fig1":                     # the shaded band: its two edges
            r = d[2]["rect"]
            points.append((panel, "shaded band, left edge (alpha)", "", f"{ax * r.x0 + bx:.5f}"))
            points.append((panel, "shaded band, right edge (alpha)", "", f"{ax * r.x1 + bx:.5f}"))
        if panel == "fig6":                     # the hollow dot marked "Break-even"
            r = d[23]["rect"]
            points.append((panel, "break-even dot (firm's rate)", "", f"{ax * (r.x0 + r.x1) / 2 + bx:.5f}"))
        if panel in ("fig2a",):
            for lab, k in (("beta 1.5", 14), ("beta 1.0", 16), ("beta 0.5", 18)):
                r = d[k]["rect"]
                points.append((panel, f"steady-state dot, {lab} (skill)", "", f"{ax * (r.x0 + r.x1) / 2 + bx:.5f}"))

for path, head, rows in ((out_points, ["panel", "curve", "x", "value"], points),
                         (out_curves, ["panel", "curve", "x", "y"], curves)):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)
print(len(points), "points,", len(curves), "vertices")
