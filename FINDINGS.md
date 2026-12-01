# Findings

Study of KoopMotion (arXiv 2509.09074v2, CoRL 2025) on the LASA handwriting dataset. One question: does the divergence term as the paper defines it (per-point divergence of the displacement field F(x) = f(x) minus x) give different SEA than the term the released code uses (squared mean of div f)?

## Primary result (inconclusive by the sealed rule)

Across 12 LASA shapes at seed 0, training with the paper's divergence term gave higher SEA than the released code's term on 11 of the 12. The mean of d = ln(SEA_paper / SEA_code) was +0.497, 95% t interval +0.246 to +0.747 (11 degrees of freedom). As a geometric mean, that is about 1.64 times the code variant's SEA.

The lower bound clears the sealed H1 target of +0.15. The protocol also says the result is inconclusive if the observed SD of d is above 0.26. The observed SD was 0.394, so under the protocol this is inconclusive, not a confirmed H1. Label: actual local execution.

Sign count: 11 of 12 shapes had d above zero. leaf1 went the other way (d = minus 0.126, SEA 347.9 paper against 394.6 code). The floor for a consistent direction was 10 of 12.

## Control beside it

The control is the code variant: the released loss unchanged, trained on the same shapes, seed, data, noise draw and shipped config. Per-shape SEA, code then paper: double_bended_line 118.2 and 368.1, leaf2 156.0 and 394.5, g 270.1 and 743.4, line 76.5 and 78.8 (smallest gap, d = +0.030). Full table in results/extension-endpoint.json.

## Mechanism check (passed)

The two terms push the field to different places. Mean div(F) over the 336 training points: code minus 1.93 to minus 1.31, paper minus 0.06 to plus 0.03. They separated on 12 of 12 shapes (floor 9 of 12). Mean absolute div(F): code 1.61, paper 0.06.

## Secondary measures (reported only)

- DTWD log ratio, paper over code: mean +0.844, 95% interval +0.390 to +1.297.
- Shapes where all 7 rollouts end within 5 units of the demonstration end point: code 10 of 12, paper 0 of 12.
- Wall time: 24 runs, 551.7 s in total, 16.9 to 49.6 s each.

Reading: in this pipeline, the code's term holds div(f) near 0, which is div(F) near minus 2, a contracting field. That contraction is what pulls rollouts into the goal. The paper's term, as written, holds div(F) near 0 and the rollouts stop short. This is a difference between the paper text and the released code, not evidence that the paper's reported numbers are wrong: the authors' results come from their code.

## Reproduction baseline

Development shape Bended Line, code variant, seeds 0 to 2 (actual local execution): mean DTWD 1655.1, mean SEA 168.7. Ordering check passed: SEA is below the lowest reported baseline SEA for that shape (6500, CLF-DM). Magnitude check failed: our SEA is about 6.5 times below the by-eye Fig. 4 value (about 1100) and on the scale of the paper's Table 1, so our SEA definition likely differs from the one behind Fig. 4. The extension compares variants inside one pipeline, so it does not depend on absolute scale.

## Checks on the result

- Separately implemented local validation: validate/validate_extension.py passed 21 of 21 checks and rejected 4 of 4 planted corruptions (results/extension-validation.json).
- Clean rerun: all 24 runs repeated in a fresh cache setup; 24 of 24 matched the first run exactly on SEA, DTWD, final distances and div(F) (results/rerun.json).

## What failed

- The first analysis attempt crashed while writing JSON (a numpy bool) and left a 282-byte partial file, results/extension-primary.json. It is kept unedited and not used. The fixed script wrote results/extension-endpoint.json.
- The direction of H1 was first written the other way in IDEAS.md (paper term lowers SEA). One development run on Bended Line (SEA 481.2 paper against 191.4 code) reversed it before the seal. Bended Line is excluded from the cohort.
- The baseline magnitude check above.

## Limits

- One seed per shape. The SD of d (0.394) is about 2.3 times the seed-only estimate of 0.17 from the development slice, so shape-to-shape variation is larger than planned, and that is why the rule returns inconclusive.
- 12 of 30 LASA shapes, one weight (0.01) for the divergence term, the shipped config (225 epochs, lr 5e-4), which differs from the paper's stated 200 epochs and lr 8e-4.
- DTWD and SEA are our own implementations; the repository ships no metric code. The validator takes the 7 per-demonstration values per run as raw input; rollouts are not stored, so those values are not recomputed.
- The paper's baselines (CLF-DM, DMP, CDSP) were not rerun.

## Unrun

- More seeds per shape, to test whether the SD of d falls under 0.26: not run. For one run, for example: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_one.py leaf1 paper 1`
- The remaining 17 LASA shapes, other divergence weights, and the optimizer-reset idea in IDEAS.md.
