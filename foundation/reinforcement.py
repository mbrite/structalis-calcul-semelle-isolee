from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class BarProposal:
    diameter_mm: float
    spacing_mm: float
    provided_As_mm2_per_m: float


def steel_area_per_meter(diameter_mm: float, spacing_mm: float) -> float:
    area_bar = math.pi * diameter_mm**2 / 4.0
    return 1000.0 * area_bar / spacing_mm


def propose_spacing(required_As_mm2_per_m: float, diameter_mm: float) -> BarProposal:
    area_bar = math.pi * diameter_mm**2 / 4.0

    if required_As_mm2_per_m <= 0:
        spacing = 300.0
    else:
        raw_spacing = 1000.0 * area_bar / required_As_mm2_per_m
        spacing = max(75.0, min(300.0, math.floor(raw_spacing / 25.0) * 25.0))

    provided = steel_area_per_meter(diameter_mm, spacing)

    return BarProposal(
        diameter_mm=diameter_mm,
        spacing_mm=spacing,
        provided_As_mm2_per_m=provided,
    )
