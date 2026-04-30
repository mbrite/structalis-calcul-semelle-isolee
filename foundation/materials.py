from __future__ import annotations

from dataclasses import dataclass


CONCRETE_CLASSES: dict[str, dict[str, float]] = {
    "C20/25": {"fck": 20.0, "fctm": 2.2},
    "C25/30": {"fck": 25.0, "fctm": 2.6},
    "C30/37": {"fck": 30.0, "fctm": 2.9},
    "C35/45": {"fck": 35.0, "fctm": 3.2},
    "C40/50": {"fck": 40.0, "fctm": 3.5},
}


@dataclass(frozen=True)
class Material:
    concrete_class: str = "C25/30"
    fyk_mpa: float = 500.0
    gamma_c: float = 1.50
    gamma_s: float = 1.15
    alpha_cc: float = 0.85

    @property
    def fck_mpa(self) -> float:
        return CONCRETE_CLASSES[self.concrete_class]["fck"]

    @property
    def fctm_mpa(self) -> float:
        return CONCRETE_CLASSES[self.concrete_class]["fctm"]

    @property
    def fcd_mpa(self) -> float:
        return self.alpha_cc * self.fck_mpa / self.gamma_c

    @property
    def fyd_mpa(self) -> float:
        return self.fyk_mpa / self.gamma_s
