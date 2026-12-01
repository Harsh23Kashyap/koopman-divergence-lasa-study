# Exposure ledger

Everything run or looked at before the seal. The evaluation cohort (12 shapes, listed in PROTOCOL.md) has not been trained, rolled out or scored.

| Date | What | Shapes | Variant | Seeds | Where |
|---|---|---|---|---|---|
| 2026-12-01 | Data equality check against shipped train.npy | bended_line | n/a | n/a | results/baseline/data-check.json |
| 2026-12-01 | Baseline fidelity runs | bended_line | code | 0, 1, 2 | results/baseline/ |
| 2026-12-01 | Discriminating-power check | bended_line | paper | 0 | results/dev/ |
| 2026-12-01 | Unit tests (synthetic arrays only) | none | n/a | n/a | tests/test_koopstudy.py |

Read before the seal from the paper only (no runs): Fig. 4 values for double_bended_line, leaf1 and leaf2, which are in the cohort.

Development result that changed the registered direction: bended_line paper seed 0, SEA 481.2, DTWD 9100.9, mean div(F) minus 0.02, rollout end distances 32.2 to 36.0 (results/dev-paper.log).
