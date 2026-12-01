# src

`koopstudy.py` trains one KoopMotion model for one LASA shape with either divergence term (`code`: squared mean of div f, as in the released code; `paper`: per-point div of F(x) = f(x) minus x, as written in the paper) and scores it with DTWD and SEA. It imports the model and lift from the MIT KoopMotion clone at private/code/koopmotion (commit 26bf433). DTWD and SEA are our implementations; the upstream repository ships no metric code.
