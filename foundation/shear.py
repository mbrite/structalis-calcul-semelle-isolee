from __future__ import annotations

import math
from dataclasses import dataclass

from .materials import Material
from .models import FoundationInput


@dataclass(frozen=True)
class ShearDirectionResult:
    direction: str
    VEd_kN_per_m: float
    vEd_MPa: float
    vRd_c_MPa: float
    utilization: float
    ok: bool


@dataclass(frozen=True)
class ShearResult:
    x: ShearDirectionResult
    y: ShearDirectionResult


def concrete_shear_resistance_mpa(material: Material, d_mm: float, rho_l: float) -> float:
    gamma_c = material.gamma_c
    fck = material.fck_mpa

    k = min(2.0, 1.0 + math.sqrt(200.0 / d_mm))
    rho = min(max(rho_l, 0.0001), 0.02)
    C_Rdc = 0.18 / gamma_c

    v_formula = C_Rdc * k * (100.0 * rho * fck) ** (1.0 / 3.0)
    v_min = 0.035 * k**1.5 * math.sqrt(fck)

    return max(v_formula, v_min)


def check_shear_direction(
    direction: str,
    q_design_kPa: float,
    cantilever_m: float,
    d_m: float,
    material: Material,
    As_mm2_per_m: float,
) -> ShearDirectionResult:
    d_mm = d_m * 1000.0
    lever_m = max(cantilever_m - d_m, 0.0)
    VEd_kN_per_m = q_design_kPa * lever_m

    vEd_MPa = (VEd_kN_per_m * 1000.0) / (1000.0 * d_mm)

    rho_l = As_mm2_per_m / (1000.0 * d_mm)
    vRd_c = concrete_shear_resistance_mpa(material, d_mm, rho_l)

    utilization = vEd_MPa / vRd_c if vRd_c > 0 else float("inf")

    return ShearDirectionResult(
        direction=direction,
        VEd_kN_per_m=VEd_kN_per_m,
        vEd_MPa=vEd_MPa,
        vRd_c_MPa=vRd_c,
        utilization=utilization,
        ok=vEd_MPa <= vRd_c,
    )


def check_shear(
    data: FoundationInput,
    material: Material,
    q_design_kPa: float,
    As_x_mm2_per_m: float,
    As_y_mm2_per_m: float,
) -> ShearResult:
    return ShearResult(
        x=check_shear_direction(
            direction="X",
            q_design_kPa=q_design_kPa,
            cantilever_m=data.cantilever_x_m,
            d_m=data.effective_depth_m,
            material=material,
            As_mm2_per_m=As_x_mm2_per_m,
        ),
        y=check_shear_direction(
            direction="Y",
            q_design_kPa=q_design_kPa,
            cantilever_m=data.cantilever_y_m,
            d_m=data.effective_depth_m,
            material=material,
            As_mm2_per_m=As_y_mm2_per_m,
        ),
    )
