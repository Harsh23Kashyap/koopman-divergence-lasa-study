# Substance

## What an expert learns

The released KoopMotion code penalises the squared mean of div f, which targets div(F) near minus 2, and on 11 of 12 LASA shapes swapping in the paper's written per-point div(F) term raised SEA (mean log ratio +0.497, 95% interval +0.246 to +0.747) and left 0 of 12 shapes with every rollout ending near the goal, against 10 of 12 for the code, though the sealed SD rule marks the SEA result inconclusive.

## Strongest objection

One seed per shape. The SD of the log ratio (0.394) is about 2.3 times the seed-only estimate, so the interval may be narrower than a multi-seed study would give, and the paper's term was run at the code's weight of 0.01 without tuning; a weight chosen for that term might close the gap.

## Auditor verdict

Accept (auditor, 2026-12-01). The study isolates one concrete difference between the paper's written divergence term and the released code, the mechanism check separated the two terms on 12 of 12 shapes, and the 24 runs were validated (21 of 21 checks, 4 of 4 corruptions rejected) and rerun exactly (24 of 24). It is not parked as thin, but it is narrow: the primary SEA result is inconclusive by its own sealed rule, there is one seed per shape, and the paper's term was not tuned. Every public statement must keep those three limits beside the numbers, as FINDINGS.md and the site do now.
