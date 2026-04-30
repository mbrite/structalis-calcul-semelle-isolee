from foundation.design import run_design
from foundation.models import FoundationInput


def test_v3_without_moment():
    data = FoundationInput(
        B_m=2.0,
        L_m=2.0,
        h_m=0.50,
        column_b_m=0.30,
        column_l_m=0.30,
        cover_m=0.05,
        bar_diameter_mm=12.0,
        NEd_kN=900.0,
        MxEd_kNm=0.0,
        MyEd_kNm=0.0,
        HEd_kN=0.0,
        qRd_kPa=300.0,
        concrete_class="C25/30",
        include_self_weight=False,
    )

    result = run_design(data)

    assert result.soil.q0_kPa == 225.0
    assert result.soil.qmax_kPa == 225.0
    assert result.soil.qmin_kPa == 225.0
    assert result.sliding.ok


def test_v3_with_moments():
    data = FoundationInput(
        B_m=2.2,
        L_m=2.2,
        h_m=0.55,
        column_b_m=0.30,
        column_l_m=0.30,
        cover_m=0.05,
        bar_diameter_mm=12.0,
        NEd_kN=900.0,
        MxEd_kNm=40.0,
        MyEd_kNm=30.0,
        HEd_kN=20.0,
        qRd_kPa=300.0,
        concrete_class="C25/30",
        include_self_weight=True,
    )

    result = run_design(data)

    assert result.soil.qmax_kPa > result.soil.q0_kPa
    assert result.soil.qmin_kPa < result.soil.q0_kPa
    assert result.bending.x.As_governing_mm2_per_m > 0
    assert result.punching.control_perimeter_m > 0
