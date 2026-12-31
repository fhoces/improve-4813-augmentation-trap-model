# Improvement report: The Augmentation Trap

| | |
|---|---|
| Study | The Augmentation Trap: AI Productivity and the Cost of Cognitive Offloading |
| Authors | Michael Caosun and Sinan Aral, 2026 |
| Version used | arXiv 2604.03501 version 7, 9 December 2026, https://arxiv.org/abs/2604.03501v7 |
| Census score before | 2 of 6: a theoretical model stated in full, with no estimate of its own; no code published |
| Census score after | 6 of 6 since 31 December 2026: a model written from the paper that needs no data and gives the authors' results on their printed settings gets level 6. Before that date: 5 of 6: our code, run on the printed parameters, gives the authors' curves in Figure 1, the figure of the main output, which is itself in words. Marks "our code", "parameters as printed", "matched on the authors' figure" |
| Date | 23 December 2026 |
| Done by | Claude Opus 5.6 (searches, plan, code, checks, report; a second agent on the same model repeated the checks and corrected the report), under the census project's improvement protocol |
| Cost | 3.96 dollars at API list prices: 2.11 for the searches, the code and its checks and 1.85 for the second check and this repository |

## 1. Summary
The paper draws eleven figures from its model and publishes no code for them. This work adds Python code that solves the model
numerically from the printed parameters. Its curves agree with the authors' in Figures 1 to 7, and the first proposition held at each
of 200 other sets of values tried. The main output is in words, so the match is with Figure 1, which draws it. This is an easy match in two ways.
Only 17 of the 24 readings of Figure 1 test much: six are zeros and a seventh is close to zero. And the figure also follows from formulas printed in the paper.

## 2. What the authors published
The paper and, on arXiv, its text source with the figure files. It says nothing about code. The authors were not contacted. Searched on
23 December 2026: arXiv (abstract page and the sources of versions 1, 3, 5, 6 and 7), GitHub, DataCite (which covers Harvard Dataverse,
openICPSR, Zenodo and Dryad), Zenodo, Hugging Face, Crossref, the second author's two pages, and one web search. None has code for this
paper. No page of the first author was found. OSF refuses automated requests; a search there the day before found nothing.

## 3. What was improved
- `improved/code/model.py` solves the worker's problem: how much AI to use at each level of skill, when using it wears skill down. The main solver
  works on a grid of skill and uses only the production function, the skill law and the objective (Equations 1, 3 and 4). The authors' formulas are coded beside it, as a second opinion.
- `improved/code/run_figures.py` gives the values behind Figures 1 to 7. `improved/code/draw.py` draws Figure 1.
- `improved/code/read_figures.py` reads the authors' curves. Their figures are vector drawings, so the points come from the file and not from a picture.
- `improved/code/checks.py` tests the code, tests Proposition 1, and compares.
- `improved/code/second_check.py` holds the tests of the second agent. It changes no default and no result.

## 4. How it was checked
The implementing agent ran every check. A second agent ran everything again with the same results, checked the order of the work in the file times
and the log, and added the tests marked "second check". The authors' curves were read and saved, then the match rule was written, and only then the model
code. The first run stopped in Figure 7 on an error of the figure script (two curves shared one key). Figures 1, 2, 4, 5 and 6 were done by then
and did not change after the fix. Figures 3 and 7 come from the second run. The model was not touched.

**The main output.** With AI that helps all skill levels equally, and a worker at full skill, there is a range of AI productivity (alpha)
in which using AI raises lifetime output and lowers output in the long run (Proposition 1). Figure 1 draws both. The rule: each change within 4 percent of the
authors', or within 0.1 percentage points when it is below 2.5.

| Figure 1, change from no AI | Authors' figure | This code |
|---|---|---|
| Lifetime output, alpha 1.0 | 2.05% | 2.04% |
| Lifetime output, alpha 1.2 | 5.90% | 5.90% |
| Lifetime output, alpha 2.0 | 41.33% | 41.33% |
| Long-run output, alpha 1.0 | -2.04% | -2.04% |
| Long-run output, alpha 1.2 | -1.04% | -1.04% |
| Long-run output, alpha 2.0 | 22.96% | 22.96% |
| Range with a long-run loss | alpha 0.7143 to 1.2857 | alpha 0.7144 to 1.2857 |

- All 24 readings pass; the largest gap is 0.02 points.
- **Seven of the 24 test little.** At alpha 0.2, 0.4 and 0.6 AI is not used and both changes are zero. At alpha 0.8 lifetime output rises by only 0.2 percent, and the rule allows 0.1 points.
  These seven pass whichever parameter is moved by a tenth. Each of the other 17 fails for at least one such move (second check).
- The rule can fail. With the learning rate, the discount rate or the diminishing-returns parameter one tenth higher, only 10 to 12 of the 24 pass. It is not
  fine: with a parameter off by 2 percent all 24 still pass (second check).
- A closer test (second check): at the 72 points stored in the authors' drawing the largest gap is 0.00002 points. The gaps in the table come from reading on
  a straight line between two stored points.
- **The figure also follows from printed formulas.** Equation 7 and the proof of Proposition 1 (p. 35) give both curves, so agreement was likely once the parameters were known. The main solver does not use them.
- Another solver, written for the second check, shares no code with the model. It chooses the whole path of AI use directly and has no value function. At six values of alpha it gives the same changes to four decimals.
- Every parameter is printed in the note of its figure (pp. 7 to 15). None was read off a figure (second check).
- Proposition 1 at 200 random sets of the four other parameters: at 1,000 points inside the range, lifetime output rises and long-run output falls. At 200 points
  just below it AI is not used, and at 81 points just above it long-run output rises. None goes against the proposition.

**Other figures,** set to be reported and not to decide. All 243 readings of Figures 2 to 7 agree. Of these, 78 are on flat lines, many at zero or one, and 13 are starting values, so they test less. The start of the trap in Figure 6 is 0.179 in both (printed 0.18). The skill
level that separates workers in Figure 7 is 2.144 here and 2.143 in the figure (printed 2.14).

**Tests of the code.** All six pass. The numerical solver agrees with the paper's formulas for Figures 1, 2, 4 and 5 and for the level in Figure 7. For Figure 1 it also agrees with a plain
search over 2,001 constant levels of use. The solver of the second check agrees on one path each of Figures 4 and 5 and two of Figure 7, and on which side of the threshold skill falls or rises. Doubling the grid moves the most sensitive path of Figure 7 by 0.003 on a scale of 0 to 5.

## 5. What it does not do
- It does not prove the propositions. The paper does that. The code shows them at work for the values tried.
- The agreement says that the figure, the formulas and the model fit together, not that the model describes real work.
- It says nothing about how large the effect is for real workers. The parameters are assumed by the authors, and no data are used.
- It does not cover Figures 8 and 9 (a second skill), so the values 93.5 and 91.4 percent in the text were not checked. Nor does it cover the two appendix figures or the extensions with bonuses, training and present bias.
- It is not the authors' code.

## 6. Choices the paper does not state
All are in `improved/out/choices.tsv`.
- **Numerical solution.** The paper does not say how its figures were computed. The comparisons use the grid solver and not the paper's formulas.
- **Grid of 2,000 steps, time step of 0.01.** Set before the first run and judged by doubling the grid.
- **Long-run output** is output where skill stops moving, starting from the worker's first skill level.
- **The random values for Proposition 1** are an addition of this work.

## 7. How to get the data
None is needed. The parameters are in the notes of Figures 1 to 7. The figure files are in the paper's source archive on arXiv.

## 8. How to run it
Python 3.11 with `requirements.txt`. From the folder `improved/`, under a minute in all:

    pip install -r requirements.txt
    python3 code/run_figures.py out/figure_readings.tsv output/
    python3 code/checks.py output/comparison.tsv
    python3 code/draw.py out/figure_readings.tsv output/figure1.png
    python3 code/second_check.py output/comparison.tsv      # half a minute

`code/read_figures.py` needs the authors' figure files. The readings are included, so the other scripts run without them. It also writes every stored point of
the curves to a second file, which is not in this repository; with that file as a second argument, `second_check.py` repeats the test at the 72 points.

## 9. Files
The authors published no code. `improved/code/` holds the programs, `improved/output/` the comparison and the drawing, `improved/out/` the
figure readings, the choices, the record of the first run and the checks of both agents, `improved/inputs/SOURCES.tsv` the address of the paper's source.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 5 of 6, does not change.

## Note of 31 December 2026: the level of the study

Some levels of the census changed on this date, after a second assessment of its studies. Nothing in the code or the results of this repository changed. The level with this improvement went from 5 to 6: a model written from the paper that needs no data and gives the authors' results on their printed settings now gets level 6. The match is still an easy one, for the two reasons in section 1.

31 December 2026: as published 2 of 6, unchanged; with this improvement 5 to 6 of 6.
