from __future__ import annotations

from dataclasses import replace

from .models import FoundationInput
from .soil import check_soil_pressure


def suggest_plan_dimensions(
    data: FoundationInput,
    max_dim_m: float = 8.0,
    step_m: float = 0.05,
) -> tuple[float | None, float | None]:
    """
    Recherche simple de dimensions B/L en conservant le ratio initial.

    Critère limité :
    - qmax <= qRd
    - qmin >= 0
    - noyau central respecté

    Ne vérifie pas flexion, cisaillement, poinçonnement.
    """
    ratio = data.L_m / data.B_m if data.B_m > 0 else 1.0
    B = data.B_m

    while B <= max_dim_m:
        L = B * ratio
        candidate = replace(data, B_m=B, L_m=L)
        try:
            candidate.validate()
            soil = check_soil_pressure(candidate)
            if soil.ok:
                return round(B, 2), round(L, 2)
        except Exception:
            pass

        B += step_m

    return None, None
