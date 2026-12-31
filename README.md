# Improvement of "The Augmentation Trap: AI Productivity and the Cost of Cognitive Offloading" (Caosun and Aral)

arXiv 2604.03501, version 7, 9 December 2026.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

**Level since 31 December 2026.** The study as published: 2 of 6. With this improvement: 6 of 6. The level with this improvement went from 5 to 6: a model written from the paper that needs no data and gives the authors' results on their printed settings now gets level 6. See the note of that date at the end of the report.

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the
paper, that solves its model of AI use and skill with the printed parameters and compares the curves with the authors' figures. The match is an easy one: the
main figure also follows from formulas printed in the paper, and 7 of its 24 readings test little (section 4 of the report). Everything is in
`improved/`. It holds none of the authors' materials.

## Where to get the original materials

- **The paper**: https://arxiv.org/abs/2604.03501v7.
- **The authors' code**: none was found. Section 2 of the report lists the places searched.
- **The authors' figures** (only to repeat the reading of their curves): the source archive at https://arxiv.org/e-print/2604.03501v7. Unpack it
  yourself in `improved/inputs/src/`.
- **Inputs**: none. The model uses no data.

## Running

Python 3.11 with numpy, scipy, matplotlib and, for the reading of the figures only, PyMuPDF (versions in `improved/requirements.txt`). From `improved/`:

    pip install -r requirements.txt
    python3 code/run_figures.py out/figure_readings.tsv output/     # Figures 1 to 7 at the points read, 5 seconds
    python3 code/checks.py output/comparison.tsv                    # tests and comparison; ends with "Match rule: holds"
    python3 code/draw.py out/figure_readings.tsv output/figure1.png
    python3 code/second_check.py output/comparison.tsv              # tests of the second agent, half a minute; ends with "all agree"
