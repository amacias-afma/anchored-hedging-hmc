"""Alternative value-function bases for the regress-later recursion.

Each basis is a *factory*: ``fit(s, values) -> callable``. The recursion evaluates the fitted
callable at successor points and integrates with the quadrature rule of Z, so any basis works;
only the monomial basis also has the closed-form MGF route (``basis.MonomialBasis``).

Prior art (see ``research/literature.md``): fitting the next-date value on a basis and taking
exact conditional expectations of the basis is "regress-later" (Glasserman & Yu; convergence
analysis with equal-mass piecewise-linear bases in Beutner, Pelsser & Schweizer). The convex
hinge variant below adds a shape constraint; it is a specification under test, not a claim.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.optimize import nnls


@dataclass
class LogPolyFactory:
    """Polynomial of given degree in the standardised log price."""

    degree: int = 4

    def fit(self, s, values):
        x = np.log(np.asarray(s, float))
        mu, sd = float(x.mean()), float(x.std()) or 1.0
        deg = self.degree

        def design(v):
            return np.vander((np.log(v) - mu) / sd, deg + 1, increasing=True)

        coef, *_ = np.linalg.lstsq(design(np.asarray(s, float)), values, rcond=None)

        def f(v):
            v = np.asarray(v, float)
            return (design(v.ravel()) @ coef).reshape(v.shape)

        return f


def _hinge_design(s, knots):
    s = np.asarray(s, float)
    return np.column_stack([np.ones_like(s), s, np.maximum(s[:, None] - knots[None, :], 0.0)])


@dataclass
class HingeFactory:
    """Continuous piecewise-linear function with knots at equal-mass quantiles of the nodes.

    Basis {1, s, (s - k_j)^+}. Linear beyond the outer knots, so extrapolation follows the
    asymptotics of a call or a put instead of exploding like a polynomial.

    convex=True constrains the kink coefficients to be >= 0 (non-negative least squares on the
    kink part), which makes the fitted value function convex.
    """

    n_knots: int = 16
    convex: bool = False

    def fit(self, s, values):
        s = np.asarray(s, float)
        probs = (np.arange(self.n_knots) + 0.5) / self.n_knots
        knots = np.unique(np.quantile(s, probs))
        design = _hinge_design(s, knots)
        if self.convex:
            # unconstrained intercept and slope: split them into positive and negative parts
            a = np.column_stack([design[:, :2], -design[:, :2], design[:, 2:]])
            sol, _ = nnls(a, values, maxiter=50 * a.shape[1])
            coef = np.concatenate([sol[:2] - sol[2:4], sol[4:]])
        else:
            coef, *_ = np.linalg.lstsq(design, values, rcond=None)

        def f(v):
            v = np.asarray(v, float)
            return (_hinge_design(v.ravel(), knots) @ coef).reshape(v.shape)

        return f


@dataclass
class MonomialFactory:
    """Monomials in s / median(s), evaluated by quadrature (for like-for-like comparisons)."""

    degree: int = 4

    def fit(self, s, values):
        ref = float(np.median(s))
        coef, *_ = np.linalg.lstsq(np.vander(s / ref, self.degree + 1, increasing=True), values, rcond=None)

        def f(v):
            v = np.asarray(v, float)
            return (np.vander(v.ravel() / ref, self.degree + 1, increasing=True) @ coef).reshape(v.shape)

        return f
