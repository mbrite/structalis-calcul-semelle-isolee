from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FoundationInput:
    # Géométrie en mètres
    B_m: float
    L_m: float
    h_m: float
    column_b_m: float
    column_l_m: float
    cover_m: float
    bar_diameter_mm: float

    # Charges
    NEd_kN: float
    MxEd_kNm: float = 0.0
    MyEd_kNm: float = 0.0
    HEd_kN: float = 0.0

    # Sol
    qRd_kPa: float = 300.0
    friction_coefficient: float = 0.50

    # Matériaux
    concrete_class: str = "C25/30"
    fyk_mpa: float = 500.0

    # Options poids propre / remblai
    include_self_weight: bool = True
    concrete_unit_weight_kN_m3: float = 25.0
    include_soil_cover: bool = False
    soil_cover_m: float = 0.0
    soil_unit_weight_kN_m3: float = 18.0

    def validate(self) -> None:
        strictly_positive = {
            "B_m": self.B_m,
            "L_m": self.L_m,
            "h_m": self.h_m,
            "column_b_m": self.column_b_m,
            "column_l_m": self.column_l_m,
            "cover_m": self.cover_m,
            "bar_diameter_mm": self.bar_diameter_mm,
            "NEd_kN": self.NEd_kN,
            "qRd_kPa": self.qRd_kPa,
            "fyk_mpa": self.fyk_mpa,
            "concrete_unit_weight_kN_m3": self.concrete_unit_weight_kN_m3,
            "soil_unit_weight_kN_m3": self.soil_unit_weight_kN_m3,
            "friction_coefficient": self.friction_coefficient,
        }

        for key, value in strictly_positive.items():
            if value <= 0:
                raise ValueError(f"{key} doit être strictement positif.")

        non_negative = {
            "MxEd_kNm": self.MxEd_kNm,
            "MyEd_kNm": self.MyEd_kNm,
            "HEd_kN": self.HEd_kN,
            "soil_cover_m": self.soil_cover_m,
        }

        for key, value in non_negative.items():
            if value < 0:
                raise ValueError(f"{key} ne peut pas être négatif dans cette version.")

        if self.column_b_m >= self.B_m:
            raise ValueError("La largeur du poteau doit être inférieure à la largeur de la semelle.")

        if self.column_l_m >= self.L_m:
            raise ValueError("La longueur du poteau doit être inférieure à la longueur de la semelle.")

        if self.cover_m >= self.h_m:
            raise ValueError("L'enrobage doit être inférieur à la hauteur de semelle.")

        if self.effective_depth_m <= 0:
            raise ValueError("La hauteur utile calculée est négative ou nulle.")

        if self.friction_coefficient > 1.5:
            raise ValueError("Le coefficient de frottement paraît trop élevé pour cette vérification indicative.")

    @property
    def area_m2(self) -> float:
        return self.B_m * self.L_m

    @property
    def volume_m3(self) -> float:
        return self.B_m * self.L_m * self.h_m

    @property
    def self_weight_kN(self) -> float:
        if not self.include_self_weight:
            return 0.0
        return self.volume_m3 * self.concrete_unit_weight_kN_m3

    @property
    def soil_cover_weight_kN(self) -> float:
        if not self.include_soil_cover:
            return 0.0
        return self.area_m2 * self.soil_cover_m * self.soil_unit_weight_kN_m3

    @property
    def vertical_design_load_kN(self) -> float:
        return self.NEd_kN + self.self_weight_kN + self.soil_cover_weight_kN

    @property
    def effective_depth_m(self) -> float:
        return self.h_m - self.cover_m - (self.bar_diameter_mm / 1000.0) / 2.0

    @property
    def cantilever_x_m(self) -> float:
        return (self.B_m - self.column_b_m) / 2.0

    @property
    def cantilever_y_m(self) -> float:
        return (self.L_m - self.column_l_m) / 2.0

    @property
    def ex_m(self) -> float:
        return self.MyEd_kNm / self.vertical_design_load_kN

    @property
    def ey_m(self) -> float:
        return self.MxEd_kNm / self.vertical_design_load_kN

    @property
    def kern_limit_x_m(self) -> float:
        return self.B_m / 6.0

    @property
    def kern_limit_y_m(self) -> float:
        return self.L_m / 6.0
