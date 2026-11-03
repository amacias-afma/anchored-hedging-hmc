"""Case 1 path-wise: joint least squares in (theta, psi) equals the projected problem in psi alone."""
import sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from anchored_hedging import legacy2015 as L


def test_joint_ls_equals_projection():
    rng = np.random.default_rng(0)
    n = 4000
    s = 100 * np.exp(0.2 * rng.standard_normal(n))
    ds = s * (np.exp(0.05 * rng.standard_normal(n)) - 1)
    y = np.maximum(s + ds - 100, 0) + 0.3 * rng.standard_normal(n)
    knots = np.quantile(s, [0.25, 0.5, 0.75])
    K = np.column_stack([np.ones(n), s, np.maximum(s[:, None] - knots, 0)])
    B = K.copy()
    X = B * ds[:, None]
    _, p = L.option_variance(K, X, y, truncate=False)
    psi_joint = p[K.shape[1]:]
    M = np.eye(n) - K @ np.linalg.solve(K.T @ K, K.T)
    psi_proj = np.linalg.lstsq(M @ X, M @ y, rcond=None)[0]
    assert np.allclose(B @ psi_joint, B @ psi_proj, atol=1e-6)
    theta = np.linalg.solve(K.T @ K, K.T @ (y - X @ psi_proj))
    assert np.allclose(K @ theta, K @ p[: K.shape[1]], atol=1e-6)
