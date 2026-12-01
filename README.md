# KoopMotion divergence term on LASA: paper text against released code

A small study of KoopMotion (arXiv 2509.09074v2, CoRL 2025), which learns motion fields with a Koopman model and tests them on the LASA handwriting shapes.

## Question

The paper defines its divergence loss per point on the displacement field F(x) = f(x) minus x. The released code penalises the squared mean of div f instead. Does using the term as written change SEA, the swept error area between rollouts and demonstrations?

## Finding

On 12 LASA shapes at seed 0, the paper's term gave higher SEA than the released term on 11 of 12. The mean of d = ln(SEA_paper / SEA_code) was +0.497, 95% t interval +0.246 to +0.747. The protocol, fixed before the runs, calls the result inconclusive when the SD of d is above 0.26; it was 0.394, so the primary result is inconclusive.

Control: the released loss, same shapes, seed, data, noise and config. Example per-shape SEA, code then paper: leaf2 156.0 and 394.5, line 76.5 and 78.8. With the code's term all 7 rollouts ended within 5 units of the goal on 10 of 12 shapes; with the paper's term on 0 of 12. Mean div(F) separated the two terms on 12 of 12 shapes.

This is a difference between the paper text and the released code. It is not a claim that the paper's reported numbers are wrong.

## What was done

- Reproduced: the released code on the development shape Bended Line, 3 seeds, mean SEA 168.7 and DTWD 1655.1. SEA is below the lowest reported baseline but about 6.5 times below the Fig. 4 reading, so our SEA scale likely differs from the one behind that figure.
- Extended and measured: 24 runs (12 shapes by 2 terms), sealed protocol in PROTOCOL.md and results/freeze.json.
- Checked: an independent validator passed 21 of 21 checks and rejected 4 of 4 planted corruptions; a clean rerun matched 24 of 24 runs exactly.
- Application: a static site with the result, the per-shape bench, a compare view and a checked export.

## Install and run

```
cd environment && uv sync -p python3.11 && cd ..
git clone https://github.com/alicekl/koopmotion private/code/koopmotion && git -C private/code/koopmotion checkout 26bf433
environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
environment/.venv/bin/python scripts/run_one.py leaf1 paper 0
```

Validator and rerun: see validate/README.md. Site: `cd website && npm ci && npm run build && npm run check && npm run preview`.

## Evidence labels

Each claim in CLAIMS.md and claims.json carries one label: actual local execution, separately implemented local validation, clean rerun or authored diagnostic.

## Limits

- One seed per shape; the spread across shapes was larger than planned.
- 12 of 30 LASA shapes, one divergence weight (0.01), the shipped config (225 epochs, lr 5e-4), which differs from the paper's 200 epochs and lr 8e-4.
- DTWD and SEA are our own implementations. The paper's baselines were not rerun.

## Licenses and credits

Our code is MIT (LICENSE). KoopMotion code is MIT and is not copied here. Data and other credits: DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Written with AI assistance and checked by the author. Not affiliated with or endorsed by the paper's authors or their institution.
