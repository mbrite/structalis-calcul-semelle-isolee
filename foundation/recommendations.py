from __future__ import annotations

from .design_types import FoundationDesignResult


def build_recommendations(result: FoundationDesignResult) -> list[str]:
    recs: list[str] = []

    if not result.soil.bearing_ok:
        recs.append("qmax dépasse qRd : augmenter B/L, réduire les charges ou revoir l'hypothèse géotechnique.")

    if not result.soil.full_contact_ok:
        recs.append("qmin est négatif : le contact complet n'est pas assuré. Analyse hors noyau central nécessaire.")

    if not result.soil.kern_ok_x or not result.soil.kern_ok_y:
        recs.append("La résultante sort du noyau central dans au moins une direction. Augmenter la semelle ou réduire les moments.")

    if not result.shear.x.ok or not result.shear.y.ok:
        recs.append("Cisaillement indicatif non satisfaisant : augmenter la hauteur utile ou revoir la géométrie.")

    if not result.punching.ok:
        recs.append("Poinçonnement indicatif non satisfaisant : augmenter h/d, agrandir le poteau ou analyser plus finement.")

    if not result.sliding.ok:
        recs.append("Glissement indicatif non satisfaisant : augmenter N stabilisant, réduire HEd ou prévoir une solution adaptée.")

    if result.bending.x.proposal.spacing_mm <= 100 or result.bending.y.proposal.spacing_mm <= 100:
        recs.append("Entraxe d'armatures serré : envisager un diamètre supérieur ou une hauteur plus importante.")

    if result.suggested_B_m and result.suggested_L_m:
        recs.append(f"Suggestion automatique : tester environ B={result.suggested_B_m:.2f} m et L={result.suggested_L_m:.2f} m.")

    if result.data.include_self_weight:
        recs.append("Le poids propre de la semelle est inclus dans N retenu.")
    else:
        recs.append("Le poids propre de la semelle n'est pas inclus : vérifier que NEd l'intègre déjà.")

    if result.data.include_soil_cover:
        recs.append("La surcharge de remblai au-dessus de la semelle est incluse dans N retenu.")

    if not recs:
        recs.append("Aucune alerte majeure dans le périmètre simplifié de la V3. Les vérifications hors périmètre restent nécessaires.")

    return recs
