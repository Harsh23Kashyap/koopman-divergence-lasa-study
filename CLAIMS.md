# Claims

Every sentence and number for the site and the email. Machine copy in claims.json.

| id | claim | label | evidence |
|---|---|---|---|
| C1 | On 12 of 12 LASA shapes at seed 0, the mean log ratio of SEA (paper divergence term over released code term) was +0.497, 95% interval +0.246 to +0.747. | actual local execution | results/extension-endpoint.json#/mean_d, #/ci95 |
| C2 | The observed SD of the log ratio was 0.394, above the sealed limit of 0.26, so the result is inconclusive under the protocol. | actual local execution | results/extension-endpoint.json#/sd_d, #/verdict |
| C3 | 11 of 12 shapes had higher SEA with the paper's term; leaf1 went the other way (log ratio minus 0.126). | actual local execution | results/extension-endpoint.json#/sign_count |
| C4 | Mean div(F) at the 336 training points separated the two terms on 12 of 12 shapes: code minus 1.93 to minus 1.31, paper minus 0.06 to plus 0.03. | actual local execution | results/extension-endpoint.json#/mechanism_check, #/per_shape |
| C5 | All 7 rollouts ended within 5 units of the goal on 10 of 12 shapes with the code's term and on 0 of 12 with the paper's term. | actual local execution | results/extension-endpoint.json#/secondary/shapes_all_rollouts_within_5_units |
| C6 | The DTWD log ratio, paper over code, was +0.844 on average, 95% interval +0.390 to +1.297. | actual local execution | results/extension-endpoint.json#/secondary/dtwd_log_ratio |
| C7 | A validator written apart from the pipeline passed 21 of 21 checks and rejected 4 of 4 planted corruptions. | separately implemented local validation | results/extension-validation.json |
| C8 | A clean rerun of all 24 runs matched the first run exactly on 24 of 24. | clean rerun | results/rerun.json |
| C9 | On the development shape Bended Line, the released code gave mean SEA 168.7 and DTWD 1655.1 over 3 seeds, below the lowest reported baseline SEA of 6500 but about 6.5 times below the Fig. 4 reading. | actual local execution | results/baseline/, BASELINE_FIDELITY.md |
| C10 | This is a difference between the paper's written loss and the released code, not a claim that the paper's numbers are wrong. | authored diagnostic | PROTOCOL.md, results/extension-endpoint.json |
| C11 | Each of the 24 runs is one shape, one variant, seed 0; 24 of 24 exited 0. | actual local execution | results/extension-run.json |
| C12 | Per-shape SEA at seed 0, code term then paper term, with the log ratio, for each of the 12 cohort shapes (added at the site stage so the application's case values trace to a claim). | actual local execution | results/extension-endpoint.json |
| C13 | Per-shape mean div(F) at the 336 training points, seed 0, code term then paper term, for each of the 12 cohort shapes (added at the site stage). | actual local execution | results/extension-endpoint.json |
