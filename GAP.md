# Gap: KoopMotion (arXiv 2509.09074v2)

## Demonstrated

- A Koopman flow field (learned Fourier-feature lift, rank-32 operator, about 70k parameters) fit to 168 subsampled points per LASA shape (7 demonstrations by 24 steps, every 40th sample) reaches mean SEA of about 1100 to 1540 mm^2 on 4 shapes (Fig. 4), against about 5280 to 11380 mm^2 for CLF-DM, DMP and CDSP. DTWD is mixed: KoopMotion is highest of 4 methods on 2 of 4 shapes and lowest on the other 2.
- The baseline numbers are copied from Ravichandar et al. 2017, not rerun, and the baselines were trained on full-rate data under their own settings.
- Goal convergence: 500 random starts per shape on all 30 shapes reach the goal or a wall (Sec. 4.1.1). Fig. 3a attributes the removal of a spurious attractor to the divergence loss together with the goal loss.
- Assumptions: 2D positions only, no robot dynamics, a fixed goal at the last demonstration point, and the shipped loss weights (1, 0.01, 0.01).

## Reproducible here

- Training and rollout run on CPU with the MIT code (commit 26bf433) and pyLasaDataset 0.1.1; the development slice (Bended Line) is checked in BASELINE_FIDELITY.md.
- DTWD and SEA are not in the repository, so the absolute numbers depend on our metric implementation. Comparisons between variants inside our pipeline do not.
- Not reproducible here: the baseline methods (no code in the repository; we use the reported numbers only), and Table 1 SEA scale (148 to 175), which is about 8 times smaller than Fig. 4 for reasons the paper does not give.

## Weakness

- The divergence term in the code is not the one in the paper. The paper penalises the divergence of the displacement field F(x) = f(x) minus x. `compute_divergence` in loss.py differentiates f(x), the next position, and the loss is the square of the mean over 4 random training points. For a 2D map, div(f) = div(F) + 2, so the code's optimum is div(F) = minus 2 on average, a contracting field, and positive and negative values can cancel.
- The paper's own limitation (Sec. 6) is that the divergence loss collapses trajectories onto one attractor and loses variation between demonstrations. A contracting target is one mechanism that would produce that collapse. The paper does not test which definition it ran.
- Smaller items: the shipped configs use 225 epochs and lr 5e-4 versus 200 and 8e-4 in S2; the training loop rebuilds the optimizer and StepLR scheduler every epoch, so the learning rate never decays and Adam moments reset each epoch; no seeds are set.

## Prior work

- The paper's own loss ablation (S7, 1440 runs over weights in {0, 0.1, 1, 10}) varies the divergence weight but not its definition, so it does not separate the two.
- Not searched beyond the paper at quick depth. The closest work met in the reading is Salam, Li and Hsieh 2023 (Online Estimation of the Koopman Operator Using Fourier Features, L4DC), the lift this paper builds on; from the citation alone it is not known to use a divergence term.

## Outcomes

- Useful: the paper-definition divergence loss changes SEA across shapes by more than the equivalence margin in PROTOCOL.md, in either direction, and the mechanism check shows the two variants reach different mean div(F) at training points (code near a negative value, paper near 0). That tells the authors which definition their numbers depend on.
- Tie: the paired SEA difference sits inside the equivalence margin. With weight 0.01 the divergence term would then be too weak to matter at either definition, which is also worth reporting.
- Failure: the mechanism check shows both variants reach the same mean div(F), so the comparison does not isolate the definition, or runs fail to converge on more than 3 of the evaluation shapes.
