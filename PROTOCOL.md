# Protocol: divergence loss definition in KoopMotion

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `prt seal`. The development slice (Bended Line) was used before the seal; see results/exposure-ledger.md. No evaluation shape has been trained or scored.

## Question

Does training KoopMotion with the paper's divergence term, the per-point divergence of the displacement field F(x) = f(x) minus x, give different SEA on LASA shapes than the term the released code uses, the squared mean of div(f(x))?

## Hypothesis

H1: the paper definition raises SEA and loses goal convergence. Mechanism: the code's target div(f) = 0 equals div(F) = minus 2, a contracting field, and contraction is what makes the goal attracting; a field held near div(F) = 0 around the data does not contract area there, so rollouts are not pulled into the goal and stop short of it. H0: the two definitions give SEA within the equivalence margin.

Registration history: IDEAS.md first predicted the opposite direction (paper definition lowers SEA). One development run (Bended Line, seed 0) reversed it before the seal: SEA 481.2 against 191.4, and rollouts ending 32.2 to 36.0 units from the goal against at most 2.21 for the code variant. That shape is excluded from the cohort.

## Data

LASA handwriting dataset from pyLasaDataset 0.1.1 (locked in environment/uv.lock), 7 demonstrations per shape, training on every 40th sample (168 pairs) exactly as upstream; evaluation against the 1000-sample demonstrations.

## Evaluation cohort

Fixed rule: the 3 Fig. 4 shapes other than the development shape (double_bended_line, leaf1, leaf2), then the first 9 remaining shapes in the order of upstream scripts/generate_lasa_data.py (angle, c, g, heee, j, j2, khamesh, line, l). 12 shapes, coded in scripts/run_extension.py as COHORT. Development slice used before the seal: bended_line only, excluded from the cohort. Seed 0 for every run.

## Methods

src/koopstudy.py: upstream model (LearnedFF lift, 1024 features, rank-32 KoopmanModel) and per-shape shipped config (225 epochs, lr 5e-4, batch 16, weights 1, 0.01, 0.01), the upstream training loop including its per-epoch optimizer rebuild, a one-step field on a 121 by 121 grid, and solve_ivp rollouts from the 7 demonstration starts. Two variants differ only in the divergence term:
- code: upstream `custom_loss` unchanged.
- paper: `loss_paper`, mean over 4 random training points of div(F)^2, same weight 0.01.

Mechanism check: mean div(F) over the 336 training points after training, per run. It must separate the variants (code below minus 0.5, paper above minus 0.5) on at least 9 of 12 shapes for the SEA comparison to count as a test of the definition.

## Control

The code variant, trained on the same shapes, seed, data, noise draw and config. It is the strongest equally informed comparison: the released method as its authors ship it. The paper's reported baselines (CLF-DM, DMP, CDSP) are not rerun.

## Primary endpoint

Per shape, d = ln(SEA_paper / SEA_code), with SEA the mean over 7 demonstrations. Endpoint: the mean of d over 12 shapes with a 95% t interval (11 degrees of freedom). Numerical target for H1: lower bound of the interval above plus 0.15. The opposite direction (upper bound below minus 0.15) is reported as evidence against H1.

## Analysis plan

- Independent unit: the shape (12). The 7 demonstrations within a shape are clustered and enter only through the shape mean.
- Seed noise from the development slice: SD of ln SEA over 3 seeds is 0.120, so the SD of d from seed noise alone is about 0.17. With n = 12 the 95% interval half-width is about 2.201 times 0.17 over the square root of 12, 0.108, and the minimum detectable effect at 80% power is about 0.137. 12 is the smallest cohort whose half-width clears the precision floor of 0.11 (n = 10 gives 0.112).
- Discriminating-power check on the development slice (one calculation, before the seal): the observed d on Bended Line was plus 0.92 at seed 0, about 6.7 times the minimum detectable effect of 0.137 and 7.7 times the seed-only SD of d, so a 12-shape cohort can resolve an effect of that size; the same development runs show the paper's ordering (code-variant SEA 151.4 to 191.4, below every reported baseline). The design was kept; only the predicted direction changed.
- Equivalence margin for a tie: d within plus or minus 0.15 (about 16% in SEA). Tie if the whole interval lies inside the margin.
- Discordant-pair floor: a sign count is reported alongside; at least 10 of 12 shapes must agree in sign for a directional claim to be called consistent.
- Inconclusive: the interval crosses a margin edge, the observed SD of d exceeds 0.26 (1.5 times the seed-only estimate), or the mechanism check fails.
- Method: paired t interval on d, computed by a script written after the runs from the JSON records; no other test.

## Secondary measures

Mean DTWD per shape (same paired log ratio, reported only); final distance of each rollout to its demonstration end point, summarised as the count of shapes whose 7 rollouts all end within 5 units, per variant; mean absolute div(F); wall seconds per run.

## Costs

24 training runs (12 shapes by 2 variants by 1 seed). Development timing: 113.8 to 147.5 seconds per run under a shared heavy queue, so about 45 to 60 minutes of CPU in total, run through `prt heavy`. Disk: under 5 MB of JSON and gzip receipts.

## Rerun tolerance

A clean rerun of any 2 cohort runs at the same seed must give SEA within 5% and mean div(F) within 0.05 of the first run. Upstream sets no seed; we set torch and numpy seeds, and any CPU nondeterminism beyond this tolerance is reported, not hidden.

## Failure handling

A run that exits nonzero or times out (1800 s) keeps its receipt and counts as failed; it is not retried in the same run directory. If more than 3 of 24 runs fail, the result is inconclusive. Corrections go in AMENDMENT-1.md and a new run directory; the first results are never overwritten (the runner skips any existing result or receipt).

## Validation scope

What this can show: whether the divergence definition changes SEA inside our pipeline on 12 LASA shapes at the shipped weight. What it cannot show: absolute agreement with Fig. 4 SEA (our SEA is about 6.5 times smaller, matching Table 1 scale), behaviour at other weights, other seeds, or any comparison with CLF-DM, DMP or CDSP.

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- The analysis script for the primary endpoint (written after the runs).
- The remaining 17 LASA shapes, more seeds, and the optimizer-reset candidate from IDEAS.md.
