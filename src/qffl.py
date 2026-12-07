"""NumPy reimplementation of q-FedAvg on the Synthetic (1, 1) data of Li et al., ICLR 2020.

Follows fair_flearn (MIT, commit f0979711): data/synthetic/generate_synthetic.py,
flearn/trainers/qffedavg.py, flearn/trainers/fedbase.py and flearn/models/synthetic/mclr.py.
"""
import numpy as np

NUM_USER = 100
DIM = 60
NUM_CLASS = 10


def generate_synthetic(seed, alpha=1.0, beta=1.0):
    """Returns per-device (X, y) lists. Upstream sets no seed; we seed one Generator per dataset."""
    rng = np.random.default_rng(seed)
    samples = rng.lognormal(4, 2, NUM_USER).astype(int) + 50
    mean_w = rng.normal(0, alpha, NUM_USER)
    big_b = rng.normal(0, beta, NUM_USER)
    cov_diag = np.power(np.arange(1, DIM + 1), -1.2)
    xs, ys = [], []
    for i in range(NUM_USER):
        mean_x = rng.normal(big_b[i], 1, DIM)
        w = rng.normal(mean_w[i], 1, (DIM, NUM_CLASS))
        b = rng.normal(mean_w[i], 1, NUM_CLASS)
        x = mean_x + rng.standard_normal((samples[i], DIM)) * np.sqrt(cov_diag)
        xs.append(x)
        ys.append(np.argmax(x @ w + b, axis=1))
    return xs, ys


def split_devices(xs, ys, seed):
    """80/10/10 train/test/validation per device, as in Appendix D.2.3."""
    rng = np.random.default_rng(seed + 10_000)
    out = []
    for x, y in zip(xs, ys):
        perm = rng.permutation(len(y))
        n = len(y)
        n_tr, n_te = int(0.8 * n), int(0.1 * n)
        tr, te, va = perm[:n_tr], perm[n_tr:n_tr + n_te], perm[n_tr + n_te:]
        out.append({"xtr": x[tr], "ytr": y[tr], "xte": x[te], "yte": y[te], "xva": x[va], "yva": y[va]})
    return out


def _logits(params, x):
    return x @ params[0] + params[1]


def ce_loss(params, x, y):
    z = _logits(params, x)
    z = z - z.max(axis=1, keepdims=True)
    logp = z - np.log(np.exp(z).sum(axis=1, keepdims=True))
    return float(-logp[np.arange(len(y)), y].mean())


def ce_grad(params, x, y):
    z = _logits(params, x)
    z = z - z.max(axis=1, keepdims=True)
    p = np.exp(z)
    p /= p.sum(axis=1, keepdims=True)
    p[np.arange(len(y)), y] -= 1.0
    p /= len(y)
    return [x.T @ p, p.sum(axis=0)]


def accuracy_counts(params, x, y):
    return int((np.argmax(_logits(params, x), axis=1) == y).sum()), len(y)


def local_sgd(params, x, y, lr, batch_size, epochs, rng):
    """Upstream mclr minimises cross entropy only: the L2 regulariser is built but never added to the loss."""
    w, b = params[0].copy(), params[1].copy()
    for _ in range(epochs):
        perm = rng.permutation(len(y))
        for s in range(0, len(y), batch_size):
            idx = perm[s:s + batch_size]
            gw, gb = ce_grad([w, b], x[idx], y[idx])
            w -= lr * gw
            b -= lr * gb
    return [w, b]


def select_clients(round_idx, train_sizes, k):
    """fedbase sampling mode 2: draw k devices without replacement, weights proportional to training size."""
    rs = np.random.RandomState(round_idx + 4)
    p = np.asarray(train_sizes, dtype=float)
    return rs.choice(len(p), k, replace=False, p=p / p.sum())


def qffedavg_step(params, devices, chosen, q, lr, batch_size, epochs, rng, mode="qffl"):
    """One server round of Algorithm 2. mode='step_only' keeps the q-FFL step length but averages uniformly."""
    big_l = 1.0 / lr
    deltas, hs, losses, dws = [], [], [], []
    for c in chosen:
        d = devices[c]
        loss = ce_loss(params, d["xtr"], d["ytr"]) + 1e-10
        new = local_sgd(params, d["xtr"], d["ytr"], lr, batch_size, epochs, rng)
        dw = [(u - v) * big_l for u, v in zip(params, new)]
        sq = sum(float((g * g).sum()) for g in dw)
        deltas.append([np.float_power(loss, q) * g for g in dw])
        hs.append(q * np.float_power(loss, q - 1) * sq + big_l * np.float_power(loss, q))
        losses.append(loss)
        dws.append(dw)
    denom = float(np.sum(hs))
    if mode == "qffl":
        upd = [sum(dl[i] for dl in deltas) / denom for i in range(2)]
        weights = np.float_power(np.asarray(losses), q) / denom
    elif mode == "step_only":
        # Same total step multiplier as q-FFL (sum_k F_k^q / sum_k h_k), spread evenly over devices.
        scale = float(np.sum(np.float_power(np.asarray(losses), q))) / denom / len(chosen)
        upd = [sum(dw[i] for dw in dws) * scale for i in range(2)]
        weights = np.full(len(chosen), scale)
    else:
        raise ValueError(mode)
    return [p - u for p, u in zip(params, upd)], np.asarray(losses), weights


def evaluate(params, devices, split="te"):
    corr, tot = [], []
    for d in devices:
        c, n = accuracy_counts(params, d["x" + split], d["y" + split])
        corr.append(c)
        tot.append(n)
    corr, tot = np.asarray(corr), np.asarray(tot)
    acc = corr / tot
    order = np.sort(acc)
    k = max(1, len(acc) // 10)
    return {
        "average_pct": 100.0 * corr.sum() / tot.sum(),
        "worst10_pct": 100.0 * order[:k].mean(),
        "best10_pct": 100.0 * order[-k:].mean(),
        "variance_pct2": float(np.var(100.0 * acc)),
        "device_acc": acc.tolist(),
    }


def train(seed, q, rounds, k=10, lr=0.1, batch_size=10, epochs=1, mode="qffl", trace_every=0):
    xs, ys = generate_synthetic(seed)
    devices = split_devices(xs, ys, seed)
    params = [np.zeros((DIM, NUM_CLASS)), np.zeros(NUM_CLASS)]
    sizes = [len(d["ytr"]) for d in devices]
    rng = np.random.default_rng(seed + 20_000)
    trace = []
    for t in range(rounds):
        chosen = select_clients(t, sizes, k)
        params, losses, weights = qffedavg_step(params, devices, chosen, q, lr, batch_size, epochs, rng, mode)
        if trace_every and t % trace_every == 0:
            trace.append({"round": t, "chosen": chosen.tolist(), "loss": losses.tolist(), "weight": weights.tolist()})
    return params, devices, trace
