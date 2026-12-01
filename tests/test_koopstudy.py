import os
import sys

import numpy as np
import pytest
import torch

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import koopstudy  # noqa: E402


def test_sea_zero_for_identical_paths():
    a = np.stack([np.linspace(0, 1, 50), np.zeros(50)], axis=1)
    assert koopstudy.swept_error_area(a, a) == 0.0


def test_sea_parallel_offset_is_rectangle_area():
    a = np.stack([np.linspace(0, 10, 11), np.zeros(11)], axis=1)
    b = a + np.array([0.0, 2.0])
    assert koopstudy.swept_error_area(a, b) == pytest.approx(20.0)


def test_dtw_identical_is_zero_and_offset_counts_each_step():
    a = np.stack([np.arange(5.0), np.zeros(5)], axis=1)
    assert koopstudy.dtw_distance(a, a) == 0.0
    assert koopstudy.dtw_distance(a, a + np.array([0.0, 1.0])) == pytest.approx(5.0)


def test_divergence_offset_is_two_for_identity_map():
    kernel = lambda x: x  # noqa: E731
    K = torch.eye(2)
    pts = torch.randn(2, 4)
    assert torch.allclose(koopstudy.divergence_paper(pts, kernel, K), torch.zeros(4), atol=1e-6)
    assert torch.allclose(koopstudy.divergence_code_raw(pts, kernel, K), torch.full((4,), 2.0), atol=1e-6)


def test_upstream_divergence_matches_mean_of_raw():
    from koopmotion.training.loss import compute_divergence
    K = torch.tensor([[0.5, 0.1], [0.2, 0.7]])
    pts = torch.randn(2, 6)
    kernel = lambda x: x  # noqa: E731
    assert compute_divergence(pts, kernel, K).item() == pytest.approx(koopstudy.divergence_code_raw(pts, kernel, K).mean().item(), abs=1e-6)


def test_runner_refuses_without_valid_seal(tmp_path, monkeypatch):
    import run_extension
    monkeypatch.setattr(run_extension, "PKG", str(tmp_path))
    (tmp_path / "results").mkdir()
    (tmp_path / "results" / "freeze.json").write_text('{"files": {"PROTOCOL.md": "0"}}')
    with pytest.raises(SystemExit):
        run_extension.main()


def test_runner_skips_existing_results(tmp_path, monkeypatch):
    import run_extension
    monkeypatch.setattr(run_extension, "PKG", str(tmp_path))
    monkeypatch.setattr(run_extension, "OUT", str(tmp_path / "ext"))
    monkeypatch.setattr(run_extension, "COHORT", ("angle",))
    monkeypatch.setattr(run_extension, "SEEDS", (0,))
    (tmp_path / "results").mkdir()
    (tmp_path / "results" / "freeze.json").write_text('{"files": {}}')
    (tmp_path / "ext").mkdir()
    for v in ("code", "paper"):
        (tmp_path / "ext" / f"angle-{v}-seed0.json").write_text("{}")
    called = []
    monkeypatch.setattr(run_extension.integrity, "run_with_receipt", lambda *a, **k: called.append(a))
    run_extension.main()
    assert called == []
    assert (tmp_path / "ext" / "angle-code-seed0.json").read_text() == "{}"


def test_cohort_excludes_dev_slice():
    import run_extension
    assert not set(run_extension.DEV_SHAPES) & set(run_extension.COHORT)
    assert len(run_extension.COHORT) == 12
