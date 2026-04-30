from __future__ import annotations

from dataclasses import dataclass

from .models import FoundationInput


@dataclass(frozen=True)
class SlidingResult:
    HEd_kN: float
    resisting_force_kN: float
    utilization: float
    ok: bool


def check_sliding(data: FoundationInput) -> SlidingResult:
    resisting = data.friction_coefficient * data.vertical_design_load_kN

    if data.HEd_kN == 0:
        utilization = 0.0
        ok = True
    else:
        utilization = data.HEd_kN / resisting if resisting > 0 else float("inf")
        ok = data.HEd_kN <= resisting

    return SlidingResult(
        HEd_kN=data.HEd_kN,
        resisting_force_kN=resisting,
        utilization=utilization,
        ok=ok,
    )
