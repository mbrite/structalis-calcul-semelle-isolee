from __future__ import annotations

import math
from dataclasses import dataclass

from .materials import Material
from .models import FoundationInput
from .shear import concrete_shear_resistance_mpa


@dataclass(frozen=True)
class PunchingResult:
    control_perimeter_m: float
    area_inside_control_m2: float
    VEd_red_kN: float
    vEd_MPa: float
    vRd_c_MPa: float
    utilization: float
    ok: bool


def check_punching(
    data: FoundationInput,
    material: Material,
    q_design_kPa: float,
    As_x_mm2_per_m: float,
    As_y_mm2_per_m: float,
) -> PunchingResult:
    d_m = data.effective_depth_m
    d_mm = d_m * 1000.0

    u_m = 2.0 * (data.column_b_m + data.column_l_m) + 4.0 * math.pi * d_m

    inside_B = min(data.B_m, data.column_b_m + 4.0 * d_m)
    inside_L = min(data.L_m, data.column_l_m + 4.0 * d_m)
    area_inside = max(0.0, inside_B * inside_L)

    reaction_inside_kN = q_design_kPa * area_inside
    VEd_red_kN = max(data.vertical_design_load_kN - reaction_inside_kN, 0.0)

    vEd_MPa = (VEd_red_kN * 1000.0) / (u_m * 1000.0 * d_mm)

    rho_x = As_x_mm2_per_m / (1000.0 * d_mm)
    rho_y = As_y_mm2_per_m / (1000.0 * d_mm)
    rho_l = math.sqrt(max(rho_x, 0.0001) * max(rho_y, 0.0001))

    vRd_c = concrete_shear_resistance_mpa(material, d_mm, rho_l)
    utilization = vEd_MPa / vRd_c if vRd_c > 0 else float("inf")

    return PunchingResult(
        control_perimeter_m=u_m,
        area_inside_control_m2=area_inside,
        VEd_red_kN=VEd_red_kN,
        vEd_MPa=vEd_MPa,
        vRd_c_MPa=vRd_c,
        utilization=utilization,
        ok=vEd_MPa <= vRd_c,
    )
