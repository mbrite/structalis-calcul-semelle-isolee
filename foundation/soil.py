from __future__ import annotations

from dataclasses import dataclass

from .models import FoundationInput


@dataclass(frozen=True)
class SoilResult:
    q0_kPa: float
    qx_kPa: float
    qy_kPa: float
    qmax_kPa: float
    qmin_kPa: float
    qRd_kPa: float
    ex_m: float
    ey_m: float
    kern_ok_x: bool
    kern_ok_y: bool
    full_contact_ok: bool
    bearing_ok: bool
    utilization: float

    @property
    def ok(self) -> bool:
        return self.full_contact_ok and self.bearing_ok and self.kern_ok_x and self.kern_ok_y


def check_soil_pressure(data: FoundationInput) -> SoilResult:
    """
    Pression sous semelle rectangulaire avec N, Mx, My.

    Hypothèse : contact complet et répartition linéaire.
    """
    N = data.vertical_design_load_kN
    q0 = N / data.area_m2

    qx = 6.0 * data.MyEd_kNm / (data.L_m * data.B_m**2)
    qy = 6.0 * data.MxEd_kNm / (data.B_m * data.L_m**2)

    qmax = q0 + abs(qx) + abs(qy)
    qmin = q0 - abs(qx) - abs(qy)

    kern_ok_x = data.ex_m <= data.kern_limit_x_m
    kern_ok_y = data.ey_m <= data.kern_limit_y_m
    full_contact_ok = qmin >= 0.0
    bearing_ok = qmax <= data.qRd_kPa
    utilization = qmax / data.qRd_kPa

    return SoilResult(
        q0_kPa=q0,
        qx_kPa=qx,
        qy_kPa=qy,
        qmax_kPa=qmax,
        qmin_kPa=qmin,
        qRd_kPa=data.qRd_kPa,
        ex_m=data.ex_m,
        ey_m=data.ey_m,
        kern_ok_x=kern_ok_x,
        kern_ok_y=kern_ok_y,
        full_contact_ok=full_contact_ok,
        bearing_ok=bearing_ok,
        utilization=utilization,
    )
