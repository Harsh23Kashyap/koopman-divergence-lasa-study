# Paper selection: Vijay Kumar, UPenn

Checked 2026-12-01. Speed-first rule (Harsh, 1 Dec): at most 2 candidates, take the first that passes. No pre-screen file exists for this professor (tracker/eligibility has no vijay-kumar-upenn.json), so candidates came from the publication list on https://www.grasp.upenn.edu/people/vijay-kumar/. The professor did not name or offer a paper.

Scanning that list, most recent items need an LLM in the loop (Safety Guardrails for LLM-Enabled Robots, SPAR, PIP-LLM), a GPU vision model (Vision Transformers for quadrotor obstacle avoidance), or hardware. KoopMotion (CoRL 2025) was the first entry with a small, CPU-sized learning problem on public data, so it was evaluated first. It passed, so no second candidate was evaluated.

## Candidate 1: KoopMotion

- Title: KoopMotion: Learning Almost Divergence Free Koopman Flow Fields for Motion Planning
- Venue and year: Conference on Robot Learning (CoRL) 2025, PMLR pages 2155 to 2169 (per the repository README citation); arXiv 2509.09074v2, 12 Nov 2025
- Authors: Alice Kate Li, Thales C. Silva, Victoria Edwards, Vijay Kumar, M. Ani Hsieh. Kumar is author 4 of 5; Hsieh is last.
- Affiliation, from the paper author block: GRASP Laboratory, University of Pennsylvania, all five authors, emails at seas.upenn.edu. Matches the arXiv author list.
- Open access: https://arxiv.org/abs/2509.09074v2 (PDF and LaTeX source bundle downloaded)
- Code: https://github.com/alicekl/koopmotion, commit 26bf433bed22ad4da08d1c507b405634e38e558f (7 Jan 2026). LICENSE file read: MIT License, "Copyright (c) 2025 alicekl".
- Data: EPFL LASA handwriting dataset via the pip package pyLasaDataset==0.1.1 (https://github.com/justagist/pyLasaDataset). That repository has no LICENSE file; its pyproject.toml declares `license = { text = "Public Domain" }`. The license of the original LASA recordings was not checked (open question).

### Feasibility gate

| Check | Result |
|---|---|
| Authorship | Pass. Kumar is a listed author, UPenn GRASP affiliation in the paper. |
| Access | Pass. arXiv PDF and source are public. |
| Artifact | Pass. MIT code, pip installable (`pip install -r requirements.txt`, `pip install -e .`), no compiled toolchain. Needs Python 3.10 or 3.11 and torch below 2.6. |
| Data | Pass. Public LASA data through pip; two shapes ship pre-generated in the repo. |
| Compute fit | Pass on paper, unrun. Configs set `training_on_gpu: false`. One shape trains on 168 points, 1024 Fourier features, rank 32, 225 epochs, batch 16 (about 70k parameters per the paper). Expected minutes per shape on a laptop CPU; not yet timed. |
| Scale | Pass. The reproduced result (Fig. 4, 4 shapes by 7 demonstrations) is the paper's full scale; no shrinking needed. |
| Timing study | None. Metrics are DTWD and SEA, not wall clock. |

Caveat that affects the reproduction: the repository has no DTWD or SEA code (searched for "dtw", "swept", "area"). Those metrics must be implemented from the paper's definition and Khansari-Zadeh et al. 2011.

### Substance scores

| Criterion | Max | Score | Reason |
|---|---|---|---|
| Scientific value | 30 | 21 | Two added loss terms on a Koopman flow field; the claim is a large SEA gain over CLF-DM, DMP and CDSP. |
| Centrality to the professor | 25 | 15 | Kumar is a middle author; the paper fits his multi-robot and flow-field planning work but is led by the Hsieh group. |
| Headroom | 20 | 16 | Baselines are copied from another paper, metric code is absent, and paper and code differ on learning rate, epochs and how divergence is computed. All are checkable here. |
| Scale invariance | 15 | 14 | The 4 by 7 experiment runs at full size on CPU. |
| Application and fit | 10 | 7 | Learning from demonstration for robot motion; plain Python and PyTorch. |
| Total | 100 | 73 | |

## Winner

Chosen paper: KoopMotion (arXiv 2509.09074v2). It is the first candidate that passed the gate: pip code under MIT, public data, and a primary experiment that should run on CPU in well under 30 minutes for the 4 shapes (estimate, unrun). The result to reproduce is Fig. 4: mean DTWD and mean SEA for Bended Line, Double Bended Line, Leaf 1 and Leaf 2.
