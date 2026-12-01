# Baseline fidelity: KoopMotion on LASA Bended Line (development slice)

Written 2026-12-01 before the baseline ran. Verdict appended after.

## Reported

Fig. 4 of arXiv 2509.09074v2 (p. 7 to 8), bar charts with no exact table. Values read by eye in private/notes/reading-notes.md (precision about plus or minus 50 for DTWD, plus or minus 100 mm^2 for SEA). For Bended Line, mean over 7 demonstrations:

- KoopMotion: DTWD about 1820, SEA about 1100 mm^2.
- Baselines copied by the authors from Ravichandar et al. 2017: SEA about 6500 (CLF-DM), 7570 (DMP), 6730 (CDSP); DTWD about 1060, 1140, 1130.
- Reported ordering on this shape: KoopMotion has the lowest SEA of 4 methods and the highest DTWD of 4.

The authors release no trained weights, outputs or logs, so this is a small rerun of the method, not a replay of released outputs.

## Ours

- Code: upstream model, lift and loss (commit 26bf433) through src/koopstudy.py, with the shipped config for lasa_bended_line (225 epochs, lr 5e-4, 1024 features, rank 32, batch 16, both auxiliary weights 0.01). The paper text says 200 epochs and lr 8e-4; we follow the code.
- Training loop mirrors scripts/run_training.py, including the AdamW optimizer and StepLR that it rebuilds every epoch.
- Data: generated from pyLasaDataset 0.1.1 with the upstream subsampling (every 40th sample, 7 by 24 = 168 pairs). Checked against the shipped data/lasa_bended_line/train.npy.
- Rollout: the upstream method (one-step displacement on a 121 by 121 grid, linear interpolation, solve_ivp from each demonstration start), compared with the 1000-sample demonstration. Only the 7 demonstration starts are rolled out, not the 100 extra grid starts, which do not enter the metrics.
- Metrics are our implementation: DTWD is the sum of Euclidean point costs along the optimal DTW path between the 1000-step demonstration and a 1000-step rollout; SEA sums the area of the quadrilateral between consecutive demonstration and rollout points, split into two triangles. Both are averaged over the 7 demonstrations. Units are the dataset's (the paper calls them mm).
- Seeds: upstream sets none. We run seeds 0, 1 and 2.
- Only Bended Line, the development slice. Baselines (CLF-DM, DMP, CDSP) are not rerun; their reported numbers are the comparison.

## Tolerance

Stated before running:

1. Ordering check (pass or fail): the mean SEA over the 3 seeds is below 6500, the lowest baseline SEA reported for Bended Line.
2. Magnitude check: mean SEA within a factor of 2 of 1100 (550 to 2200) and mean DTWD within a factor of 2 of 1820 (910 to 3640). A factor of 2 covers by-eye reading, unseeded noise and our own metric code.
3. If check 1 passes and check 2 fails, the pipeline still reproduces the ordering and the scale gap is recorded as a metric definition question; the extension compares variants inside our pipeline, so it does not depend on absolute scale.
4. If check 1 fails, the extension is not sealed until the gap is explained.

## Verdict

Run 2026-12-01, label actual local execution, through `prt heavy` (log results/baseline-dev.log, records results/baseline/bended_line-code-seed{0,1,2}.json, progress results/baseline/progress.jsonl).

| Seed | DTWD | SEA | mean div(F) at 336 training points | seconds |
|---|---|---|---|---|
| 0 | 1912.4 | 191.4 | minus 1.56 | 147.5 |
| 1 | 1543.3 | 163.3 | minus 1.52 | 113.8 |
| 2 | 1509.8 | 151.4 | minus 1.61 | 117.7 |
| Mean of 3 | 1655.1 | 168.7 | | |

1. Ordering check: pass. Mean SEA 168.7 is below 6500, the lowest reported baseline SEA, on 3 of 3 seeds.
2. Magnitude check: DTWD passes (1655.1 against about 1820, ratio 0.91). SEA fails the factor of 2 band: 168.7 against about 1100 in Fig. 4, about 6.5 times smaller. It sits inside the range of the paper's own Table 1 SEA averages (148.35 to 174.94), which average over all shapes, not Bended Line alone. Our SEA is on the scale of Table 1, not Fig. 4; the paper does not say how the two differ. Under tolerance rule 3 the reproduction stands for the ordering, and the SEA scale gap is recorded as an open metric definition question.
3. Seed spread: SD of log SEA over 3 seeds is 0.120; DTWD ranges 1509.8 to 1912.4.
4. Mechanism observation: the upstream loss leaves mean div(F) near minus 1.5 to minus 1.6, close to the minus 2 implied by its target, so the field is contracting at the training points.
5. All 21 rollouts (3 seeds by 7 demonstrations) end within 2.21 units of the demonstration end point.

Verdict: within tolerance for the ordering and DTWD; SEA scale off Fig. 4 by about 6.5 times but consistent with Table 1. Proceed to the seal.
