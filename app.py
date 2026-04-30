from __future__ import annotations

import pandas as pd
import streamlit as st

from foundation.design import run_design
from foundation.export_data import result_to_json
from foundation.materials import CONCRETE_CLASSES
from foundation.models import FoundationInput
from foundation.pressure_map import make_pressure_heatmap, make_pressure_profiles
from foundation.report import render_markdown_report


st.set_page_config(
    page_title="Structalis — Semelle isolée",
    page_icon="🏗️",
    layout="wide",
)

st.markdown(
    """
<style>
.block-container {
    padding-top: 1.4rem;
    padding-bottom: 2rem;
}
.hero {
    padding: 1.2rem 1.4rem;
    border-radius: 22px;
    background: linear-gradient(135deg, #111827 0%, #1f2937 48%, #374151 100%);
    color: white;
    margin-bottom: 1rem;
}
.hero h1 {
    margin: 0;
    font-size: 2.1rem;
}
.hero p {
    margin: .35rem 0 0 0;
    opacity: .88;
}
.card {
    border: 1px solid rgba(148, 163, 184, .25);
    border-radius: 18px;
    padding: 1rem;
    background: rgba(255, 255, 255, .04);
}
.badge-ok {
    display: inline-block;
    padding: .25rem .55rem;
    border-radius: 999px;
    background: #dcfce7;
    color: #166534;
    font-weight: 700;
}
.badge-ko {
    display: inline-block;
    padding: .25rem .55rem;
    border-radius: 999px;
    background: #fee2e2;
    color: #991b1b;
    font-weight: 700;
}
.small-note {
    color: #6b7280;
    font-size: .9rem;
}
</style>
""",
    unsafe_allow_html=True,
)

st.markdown(
    """
<div class="hero">
    <h1>Calcul pédagogique de semelle isolée</h1>
    <p>V3 — pression qmin/qmax, moments, noyau central, glissement indicatif, armatures, graphiques et rapport.</p>
</div>
""",
    unsafe_allow_html=True,
)

PRESETS = {
    "Cas standard — poteau centré": {
        "B_m": 2.20,
        "L_m": 2.20,
        "h_m": 0.55,
        "column_b_m": 0.30,
        "column_l_m": 0.30,
        "NEd_kN": 900.0,
        "MxEd_kNm": 40.0,
        "MyEd_kNm": 30.0,
        "HEd_kN": 0.0,
        "qRd_kPa": 300.0,
    },
    "Cas lourd — qRd plus faible": {
        "B_m": 2.50,
        "L_m": 2.50,
        "h_m": 0.65,
        "column_b_m": 0.40,
        "column_l_m": 0.40,
        "NEd_kN": 1500.0,
        "MxEd_kNm": 80.0,
        "MyEd_kNm": 60.0,
        "HEd_kN": 40.0,
        "qRd_kPa": 250.0,
    },
    "Cas sensible — moments élevés": {
        "B_m": 2.20,
        "L_m": 2.20,
        "h_m": 0.60,
        "column_b_m": 0.30,
        "column_l_m": 0.30,
        "NEd_kN": 750.0,
        "MxEd_kNm": 180.0,
        "MyEd_kNm": 120.0,
        "HEd_kN": 30.0,
        "qRd_kPa": 300.0,
    },
}

with st.sidebar:
    st.header("Hypothèses")
    preset_name = st.selectbox("Préremplissage", list(PRESETS.keys()))
    preset = PRESETS[preset_name]

    st.subheader("Semelle")
    B_m = st.number_input("B — largeur (m)", min_value=0.50, max_value=10.0, value=preset["B_m"], step=0.05)
    L_m = st.number_input("L — longueur (m)", min_value=0.50, max_value=10.0, value=preset["L_m"], step=0.05)
    h_m = st.number_input("h — hauteur (m)", min_value=0.20, max_value=2.00, value=preset["h_m"], step=0.05)
    cover_m = st.number_input("Enrobage indicatif (m)", min_value=0.03, max_value=0.15, value=0.05, step=0.005)
    bar_diameter_mm = st.selectbox("Diamètre barres", [8, 10, 12, 14, 16, 20, 25], index=2)

    st.subheader("Poteau")
    column_b_m = st.number_input("b₀ poteau (m)", min_value=0.15, max_value=2.00, value=preset["column_b_m"], step=0.05)
    column_l_m = st.number_input("l₀ poteau (m)", min_value=0.15, max_value=2.00, value=preset["column_l_m"], step=0.05)

    st.subheader("Actions")
    NEd_kN = st.number_input("NEd vertical (kN)", min_value=50.0, max_value=50000.0, value=preset["NEd_kN"], step=50.0)
    MxEd_kNm = st.number_input("MxEd (kNm)", min_value=0.0, max_value=20000.0, value=preset["MxEd_kNm"], step=10.0)
    MyEd_kNm = st.number_input("MyEd (kNm)", min_value=0.0, max_value=20000.0, value=preset["MyEd_kNm"], step=10.0)
    HEd_kN = st.number_input("HEd horizontal indicatif (kN)", min_value=0.0, max_value=10000.0, value=preset["HEd_kN"], step=10.0)

    st.subheader("Sol")
    qRd_kPa = st.number_input("qRd fourni (kPa)", min_value=50.0, max_value=3000.0, value=preset["qRd_kPa"], step=25.0)
    friction_coefficient = st.number_input("Coefficient frottement μ", min_value=0.10, max_value=1.50, value=0.50, step=0.05)

    st.subheader("Matériaux")
    concrete_class = st.selectbox("Béton", list(CONCRETE_CLASSES.keys()), index=1)
    fyk_mpa = st.number_input("Acier fyk (MPa)", min_value=400.0, max_value=600.0, value=500.0, step=10.0)

    st.subheader("Poids additionnels")
    include_self_weight = st.checkbox("Inclure poids propre semelle", value=True)
    concrete_unit_weight = st.number_input("Poids volumique béton (kN/m³)", min_value=20.0, max_value=30.0, value=25.0, step=0.5)

    include_soil_cover = st.checkbox("Inclure remblai au-dessus", value=False)
    soil_cover_m = st.number_input("Hauteur remblai (m)", min_value=0.0, max_value=5.0, value=0.0, step=0.10)
    soil_unit_weight = st.number_input("Poids volumique remblai (kN/m³)", min_value=10.0, max_value=25.0, value=18.0, step=0.5)

try:
    data = FoundationInput(
        B_m=B_m,
        L_m=L_m,
        h_m=h_m,
        column_b_m=column_b_m,
        column_l_m=column_l_m,
        cover_m=cover_m,
        bar_diameter_mm=float(bar_diameter_mm),
        NEd_kN=NEd_kN,
        MxEd_kNm=MxEd_kNm,
        MyEd_kNm=MyEd_kNm,
        HEd_kN=HEd_kN,
        qRd_kPa=qRd_kPa,
        friction_coefficient=friction_coefficient,
        concrete_class=concrete_class,
        fyk_mpa=fyk_mpa,
        include_self_weight=include_self_weight,
        concrete_unit_weight_kN_m3=concrete_unit_weight,
        include_soil_cover=include_soil_cover,
        soil_cover_m=soil_cover_m,
        soil_unit_weight_kN_m3=soil_unit_weight,
    )

    result = run_design(data)

    global_badge = '<span class="badge-ok">OK indicatif</span>' if result.global_ok else '<span class="badge-ko">NON OK indicatif</span>'
    st.markdown(f"### Synthèse globale {global_badge}", unsafe_allow_html=True)

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("N retenu", f"{data.vertical_design_load_kN:.1f} kN")
    c2.metric("qmax", f"{result.soil.qmax_kPa:.1f} kPa", f"{result.soil.utilization:.2f} × qRd")
    c3.metric("qmin", f"{result.soil.qmin_kPa:.1f} kPa")
    c4.metric("ex / B/6", f"{result.soil.ex_m:.3f} / {data.kern_limit_x_m:.3f}")
    c5.metric("ey / L/6", f"{result.soil.ey_m:.3f} / {data.kern_limit_y_m:.3f}")
    c6.metric("Glissement", "OK" if result.sliding.ok else "NON OK", f"{result.sliding.utilization:.2f}")

    if result.global_ok:
        st.success("Les vérifications indicatives de cette V3 sont satisfaites. Cela ne valide pas un projet réel.")
    else:
        st.warning("Une ou plusieurs vérifications indicatives ne sont pas satisfaites ou nécessitent une analyse détaillée.")

    tab_dash, tab_graphs, tab_tables, tab_report, tab_limits = st.tabs(
        ["Tableau de bord", "Graphiques", "Détails de calcul", "Exports", "Limites"]
    )

    with tab_dash:
        left, right = st.columns([1.2, 1])

        with left:
            st.subheader("Indicateurs principaux")
            dash_df = pd.DataFrame(
                [
                    {"Vérification": "Portance qmax ≤ qRd", "Taux": round(result.soil.utilization, 2), "Statut": "OK" if result.soil.bearing_ok else "NON OK"},
                    {"Vérification": "Contact complet qmin ≥ 0", "Taux": "-", "Statut": "OK" if result.soil.full_contact_ok else "NON OK"},
                    {"Vérification": "Noyau central X", "Taux": round(result.soil.ex_m / data.kern_limit_x_m, 2), "Statut": "OK" if result.soil.kern_ok_x else "NON OK"},
                    {"Vérification": "Noyau central Y", "Taux": round(result.soil.ey_m / data.kern_limit_y_m, 2), "Statut": "OK" if result.soil.kern_ok_y else "NON OK"},
                    {"Vérification": "Cisaillement X", "Taux": round(result.shear.x.utilization, 2), "Statut": "OK" if result.shear.x.ok else "NON OK"},
                    {"Vérification": "Cisaillement Y", "Taux": round(result.shear.y.utilization, 2), "Statut": "OK" if result.shear.y.ok else "NON OK"},
                    {"Vérification": "Poinçonnement", "Taux": round(result.punching.utilization, 2), "Statut": "OK" if result.punching.ok else "NON OK"},
                    {"Vérification": "Glissement indicatif", "Taux": round(result.sliding.utilization, 2), "Statut": "OK" if result.sliding.ok else "NON OK"},
                ]
            )
            st.dataframe(dash_df, use_container_width=True, hide_index=True)

        with right:
            st.subheader("Assistant dimensionnel")
            if result.suggested_B_m and result.suggested_L_m:
                st.info(f"Suggestion géométrique limitée à la pression/noyau : B ≈ {result.suggested_B_m:.2f} m ; L ≈ {result.suggested_L_m:.2f} m.")
            else:
                st.error("Aucune suggestion trouvée dans la limite de recherche.")
            st.markdown("#### Recommandations")
            for rec in result.recommendations:
                st.write(f"- {rec}")

    with tab_graphs:
        g1, g2 = st.columns([1.15, 1])
        with g1:
            st.plotly_chart(make_pressure_heatmap(data), use_container_width=True)
        with g2:
            st.plotly_chart(make_pressure_profiles(data), use_container_width=True)
            st.caption("Les graphiques supposent un contact complet et une pression linéaire. Si qmin < 0, ils ne suffisent pas pour valider le comportement réel.")

    with tab_tables:
        st.subheader("Pression et excentricités")
        soil_df = pd.DataFrame(
            [
                {
                    "N retenu (kN)": round(data.vertical_design_load_kN, 1),
                    "Poids propre (kN)": round(data.self_weight_kN, 1),
                    "Remblai (kN)": round(data.soil_cover_weight_kN, 1),
                    "ex (m)": round(result.soil.ex_m, 3),
                    "ey (m)": round(result.soil.ey_m, 3),
                    "B/6 (m)": round(data.kern_limit_x_m, 3),
                    "L/6 (m)": round(data.kern_limit_y_m, 3),
                    "q0 (kPa)": round(result.soil.q0_kPa, 1),
                    "qmax (kPa)": round(result.soil.qmax_kPa, 1),
                    "qmin (kPa)": round(result.soil.qmin_kPa, 1),
                    "qRd (kPa)": round(result.soil.qRd_kPa, 1),
                }
            ]
        )
        st.dataframe(soil_df, use_container_width=True, hide_index=True)

        st.subheader("Flexion et armatures")
        bending_df = pd.DataFrame(
            [
                {
                    "Direction": "X",
                    "Porte-à-faux (m)": round(result.bending.x.cantilever_m, 3),
                    "q calcul (kPa)": round(result.bending.x.q_design_kPa, 1),
                    "MEd (kNm/m)": round(result.bending.x.MEd_kNm_per_m, 1),
                    "As calcul (mm²/m)": round(result.bending.x.As_required_mm2_per_m),
                    "As min (mm²/m)": round(result.bending.x.As_min_mm2_per_m),
                    "As retenu (mm²/m)": round(result.bending.x.As_governing_mm2_per_m),
                    "Proposition": f"HA{result.bending.x.proposal.diameter_mm:.0f} / {result.bending.x.proposal.spacing_mm:.0f} mm",
                },
                {
                    "Direction": "Y",
                    "Porte-à-faux (m)": round(result.bending.y.cantilever_m, 3),
                    "q calcul (kPa)": round(result.bending.y.q_design_kPa, 1),
                    "MEd (kNm/m)": round(result.bending.y.MEd_kNm_per_m, 1),
                    "As calcul (mm²/m)": round(result.bending.y.As_required_mm2_per_m),
                    "As min (mm²/m)": round(result.bending.y.As_min_mm2_per_m),
                    "As retenu (mm²/m)": round(result.bending.y.As_governing_mm2_per_m),
                    "Proposition": f"HA{result.bending.y.proposal.diameter_mm:.0f} / {result.bending.y.proposal.spacing_mm:.0f} mm",
                },
            ]
        )
        st.dataframe(bending_df, use_container_width=True, hide_index=True)

        st.subheader("Cisaillement, poinçonnement, glissement")
        checks_df = pd.DataFrame(
            [
                {"Vérification": "Cisaillement X", "Sollicitation": f"{result.shear.x.vEd_MPa:.3f} MPa", "Résistance": f"{result.shear.x.vRd_c_MPa:.3f} MPa", "Taux": round(result.shear.x.utilization, 2), "Statut": "OK" if result.shear.x.ok else "NON OK"},
                {"Vérification": "Cisaillement Y", "Sollicitation": f"{result.shear.y.vEd_MPa:.3f} MPa", "Résistance": f"{result.shear.y.vRd_c_MPa:.3f} MPa", "Taux": round(result.shear.y.utilization, 2), "Statut": "OK" if result.shear.y.ok else "NON OK"},
                {"Vérification": "Poinçonnement", "Sollicitation": f"{result.punching.vEd_MPa:.3f} MPa", "Résistance": f"{result.punching.vRd_c_MPa:.3f} MPa", "Taux": round(result.punching.utilization, 2), "Statut": "OK" if result.punching.ok else "NON OK"},
                {"Vérification": "Glissement", "Sollicitation": f"{result.sliding.HEd_kN:.1f} kN", "Résistance": f"{result.sliding.resisting_force_kN:.1f} kN", "Taux": round(result.sliding.utilization, 2), "Statut": "OK" if result.sliding.ok else "NON OK"},
            ]
        )
        st.dataframe(checks_df, use_container_width=True, hide_index=True)

    with tab_report:
        report = render_markdown_report(result)
        json_payload = result_to_json(result)

        cexp1, cexp2 = st.columns(2)
        with cexp1:
            st.download_button(
                label="Télécharger le rapport Markdown",
                data=report,
                file_name="rapport-semelle-isolee-v3.md",
                mime="text/markdown",
                use_container_width=True,
            )
        with cexp2:
            st.download_button(
                label="Télécharger les données JSON",
                data=json_payload,
                file_name="donnees-semelle-isolee-v3.json",
                mime="application/json",
                use_container_width=True,
            )

        with st.expander("Voir le rapport Markdown"):
            st.markdown(report)

    with tab_limits:
        st.markdown(
            """
            ## Limites de la V3

            Cette application reste un outil pédagogique.

            Elle ne valide pas :
            - les tassements ;
            - le glissement selon toutes les règles géotechniques ;
            - le renversement complet ;
            - la portance selon une étude de sol détaillée ;
            - les combinaisons normatives ;
            - les cas avec qmin négatif ;
            - les semelles excentrées ou combinées ;
            - les dispositions constructives complètes.

            ## Lecture correcte

            Le résultat `OK indicatif` signifie seulement que les vérifications simplifiées intégrées ne déclenchent pas d'alerte.
            """
        )

except Exception as exc:
    st.error(f"Erreur dans les données ou le calcul : {exc}")
    st.stop()
