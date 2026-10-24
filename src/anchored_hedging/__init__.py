"""Anchored hedging in Hedged Monte Carlo.

Pre-G0 code. Modules implement the method; nothing here writes to ``results/``.
Notation follows ``research/theory.md``.
"""

from .basis import MonomialBasis
from .bases import HingeFactory, LogPolyFactory, MonomialFactory
from .reference import lrm_price_gbm_grid
from .gbm import bs_call_delta, bs_call_price, simulate_gbm
from .returns import EmpiricalInnovation, LocationScaleReturnModel, NormalInnovation, martingale_nodes, mixed_nodes
from .variance import VarianceHMC
from .tail import TailHMC, es_equal_weights, side_pnl

__all__ = [
    "HingeFactory",
    "LogPolyFactory",
    "MonomialFactory",
    "EmpiricalInnovation",
    "LocationScaleReturnModel",
    "MonomialBasis",
    "NormalInnovation",
    "TailHMC",
    "VarianceHMC",
    "es_equal_weights",
    "side_pnl",
    "bs_call_delta",
    "bs_call_price",
    "lrm_price_gbm_grid",
    "martingale_nodes",
    "mixed_nodes",
    "simulate_gbm",
]
