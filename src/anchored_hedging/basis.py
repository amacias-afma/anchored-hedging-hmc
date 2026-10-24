"""Value-function representation C_t(s) = sum_i gamma_i psi_i(s).

Normalised monomials ``psi_i(s) = (s / s_ref)^i``, i = 0..degree. The normalisation keeps the
design matrix well conditioned; high degrees are still ill conditioned (Vandermonde) and are
not recommended.

Monomials are chosen because their conditional expectation under the location–scale return
model is explicit through the MGF of Z (see ``variance.py``).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class MonomialBasis:
    degree: int
    s_ref: float
    gamma: np.ndarray

    @classmethod
    def fit(cls, s: np.ndarray, values: np.ndarray, degree: int) -> "MonomialBasis":
        """Least-squares fit of ``values`` on the basis at the nodes ``s``."""
        s = np.asarray(s, dtype=float)
        s_ref = float(np.median(s))
        design = np.vander(s / s_ref, degree + 1, increasing=True)
        gamma, *_ = np.linalg.lstsq(design, values, rcond=None)
        return cls(degree, s_ref, gamma)

    def __call__(self, s):
        q = np.asarray(s, dtype=float) / self.s_ref
        return np.vander(np.atleast_1d(q), self.degree + 1, increasing=True) @ self.gamma
