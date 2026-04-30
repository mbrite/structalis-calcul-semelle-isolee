from __future__ import annotations

from dataclasses import dataclass

from .bending import BendingResult
from .materials import Material
from .models import FoundationInput
from .punching import PunchingResult
from .shear import ShearResult
from .sliding import SlidingResult
from .soil import SoilResult


@dataclass(frozen=True)
class FoundationDesignResult:
    data: FoundationInput
    material: Material
    soil: SoilResult
    bending: BendingResult
    shear: ShearResult
    punching: PunchingResult
    sliding: SlidingResult
    recommendations: list[str]
    suggested_B_m: float | None = None
    suggested_L_m: float | None = None

    @property
    def global_ok(self) -> bool:
        return (
            self.soil.ok
            and self.shear.x.ok
            and self.shear.y.ok
            and self.punching.ok
            and self.sliding.ok
        )
