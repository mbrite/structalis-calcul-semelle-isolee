from __future__ import annotations

from dataclasses import dataclass

from .materials import Material
from .models import FoundationInput
from .reinforcement import BarProposal, propose_spacing


@dataclass(frozen=True)
class BendingDirectionResult:
    direction: str
    cantilever_m: float
    q_design_kPa: float
    MEd_kNm_per_m: float
    As_required_mm2_per_m: float
    As_min_mm2_per_m: float
    As_governing_mm2_per_m: float
    proposal: BarProposal


@dataclass(frozen=True)
class BendingResult:
    x: BendingDirectionResult
    y: BendingDirectionResult


def minimum_reinforcement_per_m(material: Material, d_mm: float) -> float:
    b_mm = 1000.0
    val_1 = 0.26 * material.fctm_mpa / material.fyk_mpa * b_mm * d_mm
    val_2 = 0.0013 * b_mm * d_mm
    return max(val_1, val_2)


def design_bending_direction(
    direction: str,
    q_design_kPa: float,
    cantilever_m: float,
    d_mm: float,
    material: Material,
    bar_diameter_mm: float,
) -> BendingDirectionResult:
    """
    Flexion simplifiée au nu du poteau :
    MEd = q_design * a² / 2

    q_design est pris égal à qmax pour rester conservateur.
    """
    MEd = q_design_kPa * cantilever_m**2 / 2.0
    z_mm = 0.90 * d_mm

    As_req = MEd * 1_000_000.0 / (z_mm * material.fyd_mpa)
    As_min = minimum_reinforcement_per_m(material, d_mm)
    As_gov = max(As_req, As_min)
    proposal = propose_spacing(As_gov, bar_diameter_mm)

    return BendingDirectionResult(
        direction=direction,
        cantilever_m=cantilever_m,
        q_design_kPa=q_design_kPa,
        MEd_kNm_per_m=MEd,
        As_required_mm2_per_m=As_req,
        As_min_mm2_per_m=As_min,
        As_governing_mm2_per_m=As_gov,
        proposal=proposal,
    )


def design_bending(data: FoundationInput, material: Material, q_design_kPa: float) -> BendingResult:
    d_mm = data.effective_depth_m * 1000.0

    return BendingResult(
        x=design_bending_direction(
            direction="X",
            q_design_kPa=q_design_kPa,
            cantilever_m=data.cantilever_x_m,
            d_mm=d_mm,
            material=material,
            bar_diameter_mm=data.bar_diameter_mm,
        ),
        y=design_bending_direction(
            direction="Y",
            q_design_kPa=q_design_kPa,
            cantilever_m=data.cantilever_y_m,
            d_mm=d_mm,
            material=material,
            bar_diameter_mm=data.bar_diameter_mm,
        ),
    )
