from __future__ import annotations

from .design_types import FoundationDesignResult


def status(ok: bool) -> str:
    return "OK" if ok else "NON OK"


def render_markdown_report(result: FoundationDesignResult) -> str:
    d = result.data
    m = result.material
    recs = "\n".join([f"- {rec}" for rec in result.recommendations])

    suggestion = (
        f"B={result.suggested_B_m:.2f} m ; L={result.suggested_L_m:.2f} m"
        if result.suggested_B_m and result.suggested_L_m
        else "Aucune suggestion trouvée dans les limites de recherche"
    )

    return f"""# Rapport pédagogique — semelle isolée

## 1. Avertissement

Ce rapport est généré par un outil pédagogique. Il ne constitue pas une note de calcul réglementaire.

## 2. Hypothèses principales

| Paramètre | Valeur |
|---|---:|
| Semelle B × L × h | {d.B_m:.2f} × {d.L_m:.2f} × {d.h_m:.2f} m |
| Hauteur utile indicative d | {d.effective_depth_m:.3f} m |
| Poteau | {d.column_b_m:.2f} × {d.column_l_m:.2f} m |
| NEd saisi | {d.NEd_kN:.1f} kN |
| Poids propre semelle | {d.self_weight_kN:.1f} kN |
| Poids remblai inclus | {d.soil_cover_weight_kN:.1f} kN |
| N vertical retenu | {d.vertical_design_load_kN:.1f} kN |
| MxEd | {d.MxEd_kNm:.1f} kNm |
| MyEd | {d.MyEd_kNm:.1f} kNm |
| HEd | {d.HEd_kN:.1f} kN |
| qRd sol fourni | {d.qRd_kPa:.1f} kPa |
| Béton | {m.concrete_class} |
| Acier fyk | {m.fyk_mpa:.0f} MPa |

## 3. Pression sous semelle

| Résultat | Valeur |
|---|---:|
| ex = My/N | {result.soil.ex_m:.3f} m |
| ey = Mx/N | {result.soil.ey_m:.3f} m |
| Limite noyau X = B/6 | {d.kern_limit_x_m:.3f} m |
| Limite noyau Y = L/6 | {d.kern_limit_y_m:.3f} m |
| q0 | {result.soil.q0_kPa:.1f} kPa |
| qmax | {result.soil.qmax_kPa:.1f} kPa |
| qmin | {result.soil.qmin_kPa:.1f} kPa |
| Taux qmax/qRd | {result.soil.utilization:.2f} |
| Contact complet | {status(result.soil.full_contact_ok)} |
| Portance indicative | {status(result.soil.bearing_ok)} |

## 4. Flexion et armatures

| Direction | MEd | As calcul | As min | As retenu | Proposition |
|---|---:|---:|---:|---:|---|
| X | {result.bending.x.MEd_kNm_per_m:.1f} kNm/m | {result.bending.x.As_required_mm2_per_m:.0f} mm²/m | {result.bending.x.As_min_mm2_per_m:.0f} mm²/m | {result.bending.x.As_governing_mm2_per_m:.0f} mm²/m | HA{result.bending.x.proposal.diameter_mm:.0f} / {result.bending.x.proposal.spacing_mm:.0f} mm |
| Y | {result.bending.y.MEd_kNm_per_m:.1f} kNm/m | {result.bending.y.As_required_mm2_per_m:.0f} mm²/m | {result.bending.y.As_min_mm2_per_m:.0f} mm²/m | {result.bending.y.As_governing_mm2_per_m:.0f} mm²/m | HA{result.bending.y.proposal.diameter_mm:.0f} / {result.bending.y.proposal.spacing_mm:.0f} mm |

## 5. Cisaillement, poinçonnement, glissement

| Vérification | Taux | Statut |
|---|---:|---|
| Cisaillement X | {result.shear.x.utilization:.2f} | {status(result.shear.x.ok)} |
| Cisaillement Y | {result.shear.y.utilization:.2f} | {status(result.shear.y.ok)} |
| Poinçonnement | {result.punching.utilization:.2f} | {status(result.punching.ok)} |
| Glissement | {result.sliding.utilization:.2f} | {status(result.sliding.ok)} |

## 6. Suggestion dimensionnelle

{suggestion}

## 7. Recommandations

{recs}

## 8. Conclusion

Statut global indicatif : **{status(result.global_ok)}**

Les vérifications hors périmètre restent nécessaires pour tout usage réel.
"""
