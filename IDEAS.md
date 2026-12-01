# Ideas: KoopMotion

## Candidates

1. Divergence definition: replace the code's squared mean of div(f(x)) with the paper's per-point squared div(f(x) minus x), same weight 0.01, and compare SEA and DTWD per shape. Directly tests the paper and code mismatch found in the reading.
2. Optimizer reset: keep one AdamW optimizer and one StepLR scheduler across epochs (the upstream loop rebuilds both every epoch, so the learning rate never decays). Tests whether the reported fit depends on the reset.
3. Metric scale: reconcile Fig. 4 SEA (about 1100 to 1540) with Table 1 SEA (148 to 175) by computing SEA with and without per-step normalisation. A bookkeeping check, not a method question.
4. Seed spread: train each Fig. 4 shape under several seeds to give the reported bars an error range. The paper reports one run per shape with no seed.

## Novelty check

Not searched (quick depth). The closest paper already met in the reading is Salam, Li and Hsieh 2023, "Online Estimation of the Koopman Operator Using Fourier Features" (L4DC 2023), cited by KoopMotion as the source of the learned Fourier lift. The KoopMotion S7 ablation varies the divergence weight over {0, 0.1, 1, 10} but keeps one definition, so candidate 1 is not covered by the paper itself.

## Chosen hypothesis

Candidate 1. Mechanism: the code drives the mean of div(f) toward 0, which equals a mean div(F) of minus 2 for the displacement field F = f minus x, so the code learns a field that contracts nearby trajectories together; the paper's definition drives div(F) toward 0 at each point, which keeps neighbouring trajectories apart.

Prediction (H1): with the paper definition, mean div(F) at training points is closer to 0 than with the code definition, and mean SEA per shape is lower, because rollouts from each demonstration start follow their own demonstration instead of collapsing onto a shared path.

Outcomes that can be told apart:
- H1 supported: mechanism check separates the variants and the paired log SEA ratio (paper over code) is below the negative equivalence margin.
- Opposite effect: mechanism check separates the variants and the ratio is above the positive margin (the contraction helps SEA).
- Tie: ratio inside the margin while the mechanism check separates the variants.
- Not informative: mechanism check does not separate the variants.

Revision before the seal (2026-12-01, development slice only). One paper-variant run on Bended Line (seed 0, results/dev/bended_line-paper-seed0.json) gave mean div(F) of minus 0.02 against minus 1.56 for the code variant at the same seed, so the mechanism check separates the variants. But SEA rose from 191.4 to 481.2 (ln ratio plus 0.92) and all 7 paper-variant rollouts ended 32.2 to 36.0 units from the goal, against at most 2.21 for the code variant over 3 seeds. A field held near zero divergence around the data does not contract area there, so it cannot pull neighbouring trajectories into the goal the way the code's contracting field does. The prediction direction of H1 is therefore reversed in PROTOCOL.md: the paper definition is expected to raise SEA and lose goal convergence. This is one shape and one seed, recorded as a development observation, not a result.
