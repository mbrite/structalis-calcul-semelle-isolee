# Structalis — Calcul visuel de semelle isolée

Application pédagogique de pré-dimensionnement d'une semelle isolée rectangulaire en béton armé.

Cette **V3** améliore fortement la V2 avec :

- interface Streamlit plus visuelle ;
- cartes de synthèse ;
- graphique 2D de pression sous semelle ;
- profil de pression selon X et Y ;
- moments `Mx` / `My` ;
- excentricités `ex` / `ey` ;
- noyau central ;
- `q0`, `qmin`, `qmax` ;
- poids propre de semelle ;
- surcharge de remblai optionnelle ;
- vérification glissement indicative ;
- pré-dimensionnement flexion X/Y ;
- armatures inférieures indicatives ;
- cisaillement unidirectionnel indicatif ;
- poinçonnement indicatif ;
- assistant de redimensionnement automatique B/L ;
- recommandations automatiques ;
- export rapport Markdown ;
- export des données JSON.

## Lancer l'application

```bash
python -m venv .venv
```

Windows :

```bash
.venv\Scripts\activate
```

Puis :

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Cas traité

- Semelle isolée rectangulaire
- Poteau rectangulaire centré
- Effort vertical `NEd`
- Moments optionnels `MxEd`, `MyEd`
- Effort horizontal optionnel pour glissement indicatif
- Contact complet sous semelle si `qmin >= 0`
- Pression supposée linéaire

## Hors périmètre

Cette application ne remplace pas une note de calcul et ne traite pas complètement :

- tassements ;
- portance géotechnique détaillée ;
- renversement complet ;
- cas hors noyau central avec contact partiel ;
- semelles excentrées ou combinées ;
- dispositions constructives complètes ;
- combinaisons normatives automatiques ;
- sismique ;
- interaction sol-structure.

## Avertissement

Projet pédagogique. Il ne constitue pas un logiciel réglementaire certifié.

Pour un projet réel, les vérifications doivent être reprises par un ingénieur structure et croisées avec l'étude géotechnique, les normes applicables et l'Annexe Nationale.

## À propos

Structalis est un bureau d'études structure spécialisé en diagnostic structure, expertise fissures bâtiment, calcul béton armé, charpente métallique, bois et rénovation d'ouvrages existants.

Site : https://structalis.fr
