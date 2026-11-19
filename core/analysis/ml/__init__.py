"""Lightweight model-evaluation utilities (calibration, not model training).

The prototype is rule-based; this package only provides evaluation maths so a
future calibrated model can be assessed without rewriting the engine.
"""

from core.analysis.ml.calibration import brier_score, reliability_table

__all__ = ["brier_score", "reliability_table"]
