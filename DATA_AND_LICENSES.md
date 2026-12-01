# Data and licenses

| Item | Source | License | How it is used |
|---|---|---|---|
| Our code (src/, scripts/, tests/, validate/, website/) | written for this study | MIT, see LICENSE | public |
| KoopMotion code | github.com/alicekl/koopmotion, commit 26bf433bed22ad4da08d1c507b405634e38e558f | MIT | cloned to private/code/koopmotion and imported at run time; not copied into public files |
| LASA handwriting recordings | pyLasaDataset 0.1.1 wheel (PyPI) | the wheel has no LICENSE file; its pyproject.toml declares Public Domain. A license for the original LASA recordings was not found. | loaded at run time; no copy of the recordings is in this package |
| KoopMotion paper | arXiv 2509.09074v2 | arXiv distribution license | read only; the PDF stays in private/paper |
| Vite, TypeScript | npm | MIT, Apache 2.0 | site build dev dependencies; not shipped in website/dist |

Results in results/ are our own run outputs (MIT with the code). No personal data is used.
