"""Train one KoopMotion model per LASA shape and score it with DTWD and SEA.

The model, lift and upstream loss come from the MIT-licensed KoopMotion code at
private/code/koopmotion (commit 26bf433). The training loop mirrors
scripts/run_training.py, including the optimizer and StepLR scheduler that the
upstream loop rebuilds at every epoch. Metrics follow Khansari-Zadeh et al. 2011
as described in Sec. 4.1 of the paper; the repository ships no metric code.
"""
import os
import sys

import numpy as np
import torch
import yaml
from scipy.integrate import solve_ivp
from scipy.interpolate import LinearNDInterpolator

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPSTREAM = os.path.join(PKG, "private", "code", "koopmotion")
sys.path.insert(0, os.path.join(UPSTREAM, "src"))

from koopmotion.models.koopman_model import KoopmanModel  # noqa: E402
from koopmotion.models.rff import LearnedFF  # noqa: E402
from koopmotion.training import loss as upstream_loss  # noqa: E402

RESOLUTION = 40
VARIANTS = ("code", "paper")

LASA_NAMES = {
    "angle": "Angle", "bended_line": "BendedLine", "c": "CShape", "double_bended_line": "DoubleBendedLine",
    "g": "GShape", "heee": "heee", "j": "JShape", "j2": "JShape_2", "khamesh": "Khamesh", "leaf1": "Leaf_1",
    "leaf2": "Leaf_2", "line": "Line", "l": "LShape", "n": "NShape", "p": "PShape", "r": "RShape",
    "saeghe": "Saeghe", "sharpc": "Sharpc", "sine": "Sine", "snake": "Snake", "spoon": "Spoon", "s": "Sshape",
    "trapezoid": "Trapezoid", "worm": "Worm", "w": "WShape", "z": "Zshape", "mm1": "Multi_Models_1",
    "mm2": "Multi_Models_2", "mm3": "Multi_Models_3", "mm4": "Multi_Models_4",
}


def load_config(shape):
    path = os.path.join(UPSTREAM, "configuration_files", f"lasa_{shape}", "model_config.yaml")
    with open(path) as f:
        return yaml.safe_load(f)


def demo_pairs(shape, resolution):
    """Same layout as upstream generate_lasa_data.save_data: (2, points, [input, output])."""
    import pyLasaDataset as lasa
    data = getattr(lasa.DataSet, LASA_NAMES[shape])
    blocks = []
    for demo in data.demos:
        pos = demo.pos[:, ::resolution]
        block = np.zeros((2, pos.shape[1] - 1, 2))
        block[:, :, 0] = pos[:, :-1]
        block[:, :, 1] = pos[:, 1:]
        blocks.append(block)
    return np.concatenate(blocks, axis=1), len(data.demos)


def full_demos(shape):
    import pyLasaDataset as lasa
    return [d.pos.T.copy() for d in getattr(lasa.DataSet, LASA_NAMES[shape]).demos]


def divergence_paper(x, kernel, K):
    """Per-point divergence of the displacement field F(x) = f(x) - x, the paper's F_hat."""
    x = x.clone().detach().T.requires_grad_(True)
    f_x = (K @ kernel(x.T))[:2, :].T - x
    div = torch.zeros(x.shape[0])
    for i in range(f_x.shape[1]):
        div = div + torch.autograd.grad(f_x[:, i].sum(), x, create_graph=True)[0][:, i]
    return div


def divergence_code_raw(x, kernel, K):
    """Per-point divergence of f(x) itself, the quantity upstream compute_divergence averages."""
    return divergence_paper(x, kernel, K) + 2.0


def loss_paper(args, psi_x, psi_y, U, V, goal_next, kernel, points):
    mse = torch.nn.MSELoss()
    K = U @ V.T
    koop = mse(psi_y, K @ psi_x) * args["koopman_weight"]
    goal = mse(goal_next, K @ goal_next) * args["convergence_weight"]
    div = divergence_paper(points, kernel, K)
    div_loss = torch.mean(div ** 2) * args["divergence_weight"]
    return koop + div_loss + goal, {"koopman": koop, "divergence": div_loss, "goal": goal}


def train(shape, variant, seed, epochs=None):
    if variant not in VARIANTS:
        raise ValueError(variant)
    cfg = load_config(shape)
    targs, dargs = cfg["training_args"], cfg["data_args"]
    if epochs is not None:
        targs = dict(targs, epochs_n=epochs)
    np.random.seed(seed)
    torch.manual_seed(seed)
    pairs, _ = demo_pairs(shape, RESOLUTION)
    inputs = pairs[:, :, 0].copy()
    outputs = pairs[:, :, 1].copy()
    step_norm = np.linalg.norm(np.mean(inputs - outputs, axis=1))
    outputs[:, :-1] += np.random.normal(0, step_norm * dargs["training_noise_sigma"], outputs[:, :-1].shape)
    x_in = torch.tensor(inputs.astype(np.float32))
    x_out = torch.tensor(outputs.astype(np.float32))
    both = torch.concatenate([torch.tensor(inputs), torch.tensor(outputs)], axis=1).float()

    model = KoopmanModel(LearnedFF(targs["append_inputs"], targs["num_rff"], 2), targs, 2)
    loss_fn = upstream_loss.custom_loss if variant == "code" else loss_paper
    n = x_out.shape[-1]
    for _ in range(targs["epochs_n"]):
        opt = torch.optim.AdamW(model.parameters(), lr=float(targs["lr"]), weight_decay=float(targs["weight_decay"]))
        perm = torch.randperm(n)
        for b in range(0, n, targs["batch_size"]):
            opt.zero_grad()
            idx = perm[b:b + targs["batch_size"]]
            points = both.T[torch.randint(0, both.shape[1], (4,))].T.contiguous()
            psi_x, _ = model(x_in[:, idx])
            psi_y, _ = model(x_out[:, idx])
            goal_next, _ = model(x_out[:, -1].reshape(-1, 1))
            loss, _ = loss_fn(targs, psi_x, psi_y, model.U, model.V, goal_next, model.observables, points)
            loss.backward()
            opt.step()
    return model, cfg, both


def vector_field(model, cfg):
    rargs, dargs = cfg["reconstruction_args"], cfg["data_args"]
    xs = np.linspace(*dargs["bounds_x"], rargs["num_cols"])
    ys = np.linspace(*dargs["bounds_y"], rargs["num_rows"])
    gx, gy = np.meshgrid(xs, ys)
    grid = np.vstack((gx.ravel(), gy.ravel()))
    with torch.no_grad():
        K = model.U @ model.V.T
        nxt = (K @ model.observables(torch.tensor(grid, dtype=torch.float32)))[:2].numpy()
    return grid, nxt


def rollouts(grid, nxt, demos):
    """Upstream checking_trajectories: integrate the interpolated one-step displacement from each demo start."""
    vecs = (nxt - grid).T
    ivx = LinearNDInterpolator(grid.T, vecs[:, 0])
    ivy = LinearNDInterpolator(grid.T, vecs[:, 1])

    def rhs(_t, s):
        vx, vy = ivx(s[0], s[1]), ivy(s[0], s[1])
        if np.isnan(vx) or np.isnan(vy):
            return [0.0, 0.0]
        return [float(vx), float(vy)]

    out = []
    for demo in demos:
        steps = demo.shape[0]
        end_t = steps / RESOLUTION
        sol = solve_ivp(rhs, (0, end_t), demo[0], t_eval=np.linspace(0, end_t, steps))
        traj = sol.y.T
        if traj.shape[0] < steps:
            traj = np.vstack([traj, np.repeat(traj[-1:], steps - traj.shape[0], axis=0)])
        out.append(traj)
    return out


def dtw_distance(a, b):
    """Sum of Euclidean point costs along the optimal DTW alignment."""
    cost = np.sqrt(((a[:, None, :] - b[None, :, :]) ** 2).sum(-1))
    n, m = cost.shape
    acc = np.full((n + 1, m + 1), np.inf)
    acc[0, 0] = 0.0
    for i in range(1, n + 1):
        row = acc[i]
        prev = acc[i - 1]
        c = cost[i - 1]
        best = np.minimum(prev[1:], prev[:-1])
        for j in range(1, m + 1):
            row[j] = c[j - 1] + min(best[j - 1], row[j - 1])
    return float(acc[n, m])


def _tri(p, q, r):
    return 0.5 * np.abs((q[:, 0] - p[:, 0]) * (r[:, 1] - p[:, 1]) - (r[:, 0] - p[:, 0]) * (q[:, 1] - p[:, 1]))


def swept_error_area(demo, rep):
    """Sum over t of the quadrilateral (demo_t, demo_t+1, rep_t+1, rep_t), split into two triangles."""
    d0, d1, r0, r1 = demo[:-1], demo[1:], rep[:-1], rep[1:]
    return float(np.sum(_tri(d0, d1, r1) + _tri(d0, r1, r0)))


def mean_divergences(model, points):
    K = model.U @ model.V.T
    div_disp = divergence_paper(points, model.observables, K).detach().numpy()
    return {"mean_div_displacement": float(div_disp.mean()), "mean_abs_div_displacement": float(np.abs(div_disp).mean())}


def evaluate(shape, variant, seed, epochs=None):
    model, cfg, both = train(shape, variant, seed, epochs)
    grid, nxt = vector_field(model, cfg)
    demos = full_demos(shape)
    reps = rollouts(grid, nxt, demos)
    dtwd = [dtw_distance(d, r) for d, r in zip(demos, reps)]
    sea = [swept_error_area(d, r) for d, r in zip(demos, reps)]
    rec = {"shape": shape, "variant": variant, "seed": seed, "epochs": cfg["training_args"]["epochs_n"] if epochs is None else epochs,
           "dtwd_mean": float(np.mean(dtwd)), "sea_mean": float(np.mean(sea)), "dtwd": dtwd, "sea": sea,
           "final_dist_to_goal": [float(np.linalg.norm(r[-1] - d[-1])) for d, r in zip(demos, reps)]}
    rec.update(mean_divergences(model, both))
    return rec
