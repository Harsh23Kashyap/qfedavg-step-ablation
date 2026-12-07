import json
import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import qffl  # noqa: E402
import run_extension  # noqa: E402
import extension_worker  # noqa: E402


def _devices(seed=7):
    xs, ys = qffl.generate_synthetic(seed)
    return qffl.split_devices(xs, ys, seed)


def test_generator_is_deterministic():
    a, b = qffl.generate_synthetic(3), qffl.generate_synthetic(3)
    assert all(np.array_equal(x, y) for x, y in zip(a[0], b[0]))
    assert len(a[0]) == 100 and a[0][0].shape[1] == 60


def test_split_is_80_10_10():
    d = _devices()[0]
    n = len(d["ytr"]) + len(d["yte"]) + len(d["yva"])
    assert len(d["ytr"]) == int(0.8 * n)


def test_gradient_matches_finite_difference():
    rng = np.random.default_rng(0)
    p = [rng.normal(size=(60, 10)) * 0.1, rng.normal(size=10) * 0.1]
    x, y = rng.normal(size=(20, 60)), rng.integers(0, 10, 20)
    g = qffl.ce_grad(p, x, y)
    eps = 1e-6
    p2 = [p[0].copy(), p[1].copy()]
    p2[0][3, 4] += eps
    num = (qffl.ce_loss(p2, x, y) - qffl.ce_loss(p, x, y)) / eps
    assert abs(num - g[0][3, 4]) < 1e-4


def _step(q, mode, chosen=(0, 1, 2, 3)):
    devs = _devices()
    p = [np.zeros((60, 10)), np.zeros(10)]
    new, losses, w = qffl.qffedavg_step(p, devs, np.array(chosen), q, 0.1, 10, 1, np.random.default_rng(1), mode)
    return p, new, losses, w


def test_q0_is_plain_average_of_local_models():
    devs = _devices()
    p = [np.zeros((60, 10)), np.zeros(10)]
    _, new, _, _ = _step(0.0, "qffl")
    rng = np.random.default_rng(1)
    locals_ = [qffl.local_sgd(p, devs[c]["xtr"], devs[c]["ytr"], 0.1, 10, 1, rng) for c in (0, 1, 2, 3)]
    avg = np.mean([m[0] for m in locals_], axis=0)
    assert np.allclose(new[0], avg)


def test_step_only_has_uniform_weights_and_qffl_total_multiplier():
    _, _, losses, w_step = _step(1.0, "step_only")
    _, _, _, w_q = _step(1.0, "qffl")
    assert np.allclose(w_step, w_step[0])
    assert np.isclose(w_step.sum(), w_q.sum())
    assert np.argmax(w_q) == np.argmax(losses)


def test_high_loss_share():
    trace = [{"loss": [1, 2, 3, 4], "weight": [1, 1, 1, 1]}]
    assert extension_worker.high_loss_share(trace) == pytest.approx(0.5)


def test_runner_refuses_existing_output(tmp_path, monkeypatch):
    monkeypatch.setattr(run_extension.integrity, "check_seal", lambda root: [])
    out = tmp_path / "exists"
    out.mkdir()
    with pytest.raises(SystemExit):
        run_extension.check_ready(str(tmp_path), str(out))


def test_runner_refuses_broken_seal(tmp_path, monkeypatch):
    monkeypatch.setattr(run_extension.integrity, "check_seal", lambda root: ["changed: PROTOCOL.md"])
    with pytest.raises(SystemExit):
        run_extension.check_ready(str(tmp_path), str(tmp_path / "new"))


def test_worker_refuses_existing_file(tmp_path):
    f = tmp_path / "x.json"
    f.write_text(json.dumps({}))
    with pytest.raises(SystemExit):
        extension_worker.main(1, 0.0, "qffl", 1, str(f))
