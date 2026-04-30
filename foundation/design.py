from __future__ import annotations

from .bending import design_bending
from .design_types import FoundationDesignResult
from .materials import Material
from .models import FoundationInput
from .optimizer import suggest_plan_dimensions
from .punching import check_punching
from .recommendations import build_recommendations
from .shear import check_shear
from .sliding import check_sliding
from .soil import check_soil_pressure


def run_design(data: FoundationInput) -> FoundationDesignResult:
    data.validate()

    material = Material(
        concrete_class=data.concrete_class,
        fyk_mpa=data.fyk_mpa,
    )

    soil = check_soil_pressure(data)
    q_design = max(soil.qmax_kPa, soil.q0_kPa)

    bending = design_bending(data, material, q_design)

    shear = check_shear(
        data=data,
        material=material,
        q_design_kPa=q_design,
        As_x_mm2_per_m=bending.x.As_governing_mm2_per_m,
        As_y_mm2_per_m=bending.y.As_governing_mm2_per_m,
    )

    punching = check_punching(
        data=data,
        material=material,
        q_design_kPa=q_design,
        As_x_mm2_per_m=bending.x.As_governing_mm2_per_m,
        As_y_mm2_per_m=bending.y.As_governing_mm2_per_m,
    )

    sliding = check_sliding(data)
    suggested_B, suggested_L = suggest_plan_dimensions(data)

    provisional = FoundationDesignResult(
        data=data,
        material=material,
        soil=soil,
        bending=bending,
        shear=shear,
        punching=punching,
        sliding=sliding,
        recommendations=[],
        suggested_B_m=suggested_B,
        suggested_L_m=suggested_L,
    )

    return FoundationDesignResult(
        data=data,
        material=material,
        soil=soil,
        bending=bending,
        shear=shear,
        punching=punching,
        sliding=sliding,
        recommendations=build_recommendations(provisional),
        suggested_B_m=suggested_B,
        suggested_L_m=suggested_L,
    )
