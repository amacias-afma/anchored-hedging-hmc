"""Case 1-3 path-wise (theory §3.0): correctness checks B1, B5 of research/validation-classical.md."""
import sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from anchored_hedging import simulate_gbm
from anchored_hedging.pathwise import PathwiseHMC, es_sorted, es_lp
from anchored_hedging.regress_now import HingeBasis, RegressNowVariance

call = lambda s: np.maximum(s - 100.0, 0.0)


def _date_data(seed=0, n=3000):
    rng = np.random.default_rng(seed)
    s = 100 * np.exp(0.2 * rng.standard_normal(n))
    s1 = s * np.exp(0.05 * rng.standard_normal(n) + 0.004)
    disc = np.exp(-0.05 / 12)
    b = HingeBasis(4)
    ctx = b.context(s, s1, 100.0, 0.05, 1 / 12)
    return b.design_c(s, ctx), b.design_phi(s, ctx), s1 * disc - s, disc * call(s1)


def test_var_equals_regress_now():
    p = simulate_gbm(100.0, 0.10, 0.2, 1.0, 12, 4000, seed=1)
    a = PathwiseHMC(0.05, 1 / 12, call, HingeBasis(8), 100.0, case="var").fit(p)
    b = RegressNowVariance(0.05, 1 / 12, call, HingeBasis(8), 100.0).fit(p)
    assert abs(a.price - b.price) < 1e-8 and abs(a.hedge0 - b.hedge0) < 1e-8
    s = np.linspace(80, 120, 9)
    assert np.allclose(a.hedge(6, s), b.hedge(6, s), atol=1e-7)


def test_lp_value_is_es_and_projection_holds():
    k, bm, dx, y = _date_data()
    for side in ("seller", "buyer"):
        m = PathwiseHMC(0.05, 1 / 12, call, None, 100.0, case="es", side=side)
        theta, psi, _, info = m.solve_date(k, bm, dx, y)
        assert abs(info["lp_objective"] - info["es"]) < 1e-6 * max(1, abs(info["es"]))
        j = y - k @ theta - (bm * dx[:, None]) @ psi
        assert np.max(np.abs(k.T @ j)) < 1e-6 * len(y)


def test_brute_force_one_parameter():
    rng = np.random.default_rng(3)
    n = 2000
    dx = rng.standard_normal(n)
    y = np.maximum(dx, 0) + 0.1 * rng.standard_normal(n)
    yt, xt = y - y.mean(), (dx - dx.mean())[:, None]
    psi, fun = es_lp(yt, xt, 1.0, 0.95)
    grid = np.linspace(-1, 2, 3001)
    vals = [es_sorted(yt - g * xt[:, 0], 0.95) for g in grid]
    assert abs(fun - min(vals)) < 1e-3 and abs(psi[0] - grid[int(np.argmin(vals))]) < 5e-3


def test_translation_shifts_only_constant():
    k, bm, dx, y = _date_data(5)
    m = PathwiseHMC(0.05, 1 / 12, call, None, 100.0, case="es")
    t1, p1, _, _ = m.solve_date(k, bm, dx, y)
    t2, p2, _, _ = m.solve_date(k, bm, dx, y + 3.0)
    assert np.allclose(p1, p2, atol=1e-6)
    assert np.allclose(k @ t2 - k @ t1, 3.0, atol=1e-5)


def test_anchor_limits():
    k, bm, dx, y = _date_data(7)
    es = PathwiseHMC(0.05, 1 / 12, call, None, 100.0, case="es").solve_date(k, bm, dx, y)
    a0 = PathwiseHMC(0.05, 1 / 12, call, None, 100.0, case="anchor", gamma=0.0).solve_date(k, bm, dx, y)
    big = PathwiseHMC(0.05, 1 / 12, call, None, 100.0, case="anchor", gamma=1e3).solve_date(k, bm, dx, y)
    assert abs(a0[3]["es"] - es[3]["es"]) < 1e-8
    x = bm * dx[:, None]
    assert np.allclose(x @ big[1], x @ big[2], atol=1e-5)  # pinned to the variance hedge
    mid = PathwiseHMC(0.05, 1 / 12, call, None, 100.0, case="anchor", gamma=0.05).solve_date(k, bm, dx, y)
    assert es[3]["es"] - 1e-9 <= mid[3]["es"] <= big[3]["es"] + 1e-9


def test_variance_side_symmetric():
    p = simulate_gbm(100.0, 0.10, 0.2, 1.0, 6, 3000, seed=2)
    a = PathwiseHMC(0.05, 1 / 6, call, HingeBasis(6), 100.0, case="var", side="seller").fit(p)
    b = PathwiseHMC(0.05, 1 / 6, call, HingeBasis(6), 100.0, case="var", side="buyer").fit(p)
    assert a.price == b.price and a.hedge0 == b.hedge0


def test_es_reg_limits():
    """es_reg: gamma = 0 is pure ES; large gamma zeroes the kink coefficients (linear hedge)."""
    import numpy as np
    from anchored_hedging import simulate_gbm
    from anchored_hedging.pathwise import PathwiseHMC
    from anchored_hedging.regress_now import HingeBasis
    call = lambda s: np.maximum(s - 100.0, 0.0)
    paths = simulate_gbm(100.0, 0.10, 0.20, 1.0, 3, 3000, seed=1)
    b = HingeBasis(4)
    es = PathwiseHMC(0.05, 1 / 3, call, b, 100.0, case="es").fit(paths)
    r0 = PathwiseHMC(0.05, 1 / 3, call, b, 100.0, case="es_reg", gamma=0.0).fit(paths)
    rbig = PathwiseHMC(0.05, 1 / 3, call, b, 100.0, case="es_reg", gamma=1e3).fit(paths)
    for j in range(1, 3):
        assert np.allclose(es.psi[j], r0.psi[j], atol=1e-6)
        assert np.max(np.abs(rbig.psi[j][2:])) < 1e-8


def test_exploratory_regularisers_limits():
    """gamma = 0 gives pure ES; anchor_raw and anchor_fn pin to the variance hedge for large gamma."""
    import numpy as np
    from anchored_hedging import simulate_gbm
    from anchored_hedging.pathwise import PathwiseHMC
    from anchored_hedging.regress_now import HingeBasis
    call = lambda s: np.maximum(s - 100.0, 0.0)
    paths = simulate_gbm(100.0, 0.10, 0.20, 1.0, 3, 3000, seed=2)
    b = HingeBasis(4)
    es = PathwiseHMC(0.05, 1 / 3, call, b, 100.0, case="es").fit(paths)
    var = PathwiseHMC(0.05, 1 / 3, call, b, 100.0, case="var").fit(paths)
    for case in ("anchor_raw", "anchor_fn", "es_wnorm"):
        m0 = PathwiseHMC(0.05, 1 / 3, call, b, 100.0, case=case, gamma=0.0).fit(paths)
        assert np.allclose(m0.psi[1], es.psi[1], atol=1e-6), case
    for case in ("anchor_raw", "anchor_fn"):
        mb = PathwiseHMC(0.05, 1 / 3, call, b, 100.0, case=case, gamma=1e4).fit(paths)
        assert np.allclose(mb.psi[1], var.psi[1], atol=1e-5), case


def test_f1_rivals_limits():
    """mix: w = 0 variance, w = 1 pure ES; anchor_l2: QP at tiny gamma ~ ES objective, large gamma -> variance."""
    import numpy as np
    from anchored_hedging import simulate_gbm
    from anchored_hedging.pathwise import PathwiseHMC, es_lp, es_qp
    from anchored_hedging.regress_now import HingeBasis
    call = lambda s: np.maximum(s - 100.0, 0.0)
    paths = simulate_gbm(100.0, 0.10, 0.20, 1.0, 3, 3000, seed=2)
    b = HingeBasis(4)
    es = PathwiseHMC(0.05, 1 / 3, call, b, 100.0, case="es").fit(paths)
    var = PathwiseHMC(0.05, 1 / 3, call, b, 100.0, case="var").fit(paths)
    m0 = PathwiseHMC(0.05, 1 / 3, call, b, 100.0, case="mix", gamma=0.0).fit(paths)
    m1 = PathwiseHMC(0.05, 1 / 3, call, b, 100.0, case="mix", gamma=1.0).fit(paths)
    assert np.allclose(m0.psi[1], var.psi[1]) and np.allclose(m1.psi[1], es.psi[1], atol=1e-8)
    mb = PathwiseHMC(0.05, 1 / 3, call, b, 100.0, case="anchor_l2", gamma=1e5).fit(paths)
    assert np.allclose(mb.psi[1], var.psi[1], atol=1e-3)
    # QP objective at small gamma matches the LP optimum up to the penalty
    rng = np.random.default_rng(0)
    xt = rng.normal(size=(2000, 3)); yt = xt @ np.array([1.0, -0.5, 0.2]) + rng.standard_t(3, 2000)
    p_lp, f_lp = es_lp(yt, xt, 1.0, 0.975)
    p_qp, f_qp = es_qp(yt, xt, 1.0, 0.975, 1e-9, np.zeros(3))
    assert abs(f_lp - f_qp) < 1e-5
