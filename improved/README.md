# Code for the model of "The Augmentation Trap"

Caosun and Aral (2026), arXiv 2604.03501 version 7. The authors published no code. This is new Python code written from the paper. It
is not the authors' code. See [`../IMPROVEMENT-REPORT.md`](../IMPROVEMENT-REPORT.md).

| File | What it does |
|---|---|
| `code/read_figures.py` | reads the authors' curves from the vector figures in the paper's arXiv source (run before the model was written) |
| `code/model.py` | the model: a numerical solver that uses only the production function, the skill law and the objective, and the paper's own formulas beside it |
| `code/run_figures.py` | Figures 1 to 7 at the points read, into `output/comparison.tsv` |
| `code/checks.py` | tests of the code, the test of Proposition 1, the comparison under the match rule |
| `code/draw.py` | Figure 1 redrawn, `output/figure1.png` |
| `code/second_check.py` | tests of the second agent: another solver, how much the readings of Figure 1 test, the points stored in the authors' drawing |

Run from this folder, under a minute in all:

    pip install -r requirements.txt
    python3 code/run_figures.py out/figure_readings.tsv output/
    python3 code/checks.py output/comparison.tsv
    python3 code/draw.py out/figure_readings.tsv output/figure1.png
    python3 code/second_check.py output/comparison.tsv

No data are needed. To read the figures again, download https://arxiv.org/e-print/2604.03501v7, unpack it in `inputs/src/`, and run
`python3 code/read_figures.py inputs/src out/figure_readings.tsv out/figure_curves.tsv`. The second file is not in this repository. With it,
`python3 code/second_check.py output/comparison.tsv out/figure_curves.tsv` repeats the third part of the second check.

Switches: `Params(alpha, beta, gamma, kappa, delta, Sbar)` and `SolverA(params, n)` in `code/model.py`, n being the number of grid
steps. Choices are in `out/choices.tsv`.
