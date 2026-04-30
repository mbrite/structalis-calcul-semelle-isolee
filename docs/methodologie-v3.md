# Méthodologie V3

## Pression sous semelle

Pour une semelle rectangulaire en contact complet :

```txt
q0 = N / (B × L)
qmax = q0 + 6My/(L×B²) + 6Mx/(B×L²)
qmin = q0 - 6My/(L×B²) - 6Mx/(B×L²)
```

## Noyau central

```txt
ex = My / N
ey = Mx / N
```

Critères indicatifs :

```txt
ex ≤ B/6
ey ≤ L/6
qmin ≥ 0
```

## Flexion

L'application utilise une approche simplifiée :

```txt
MEd = qmax × a² / 2
```

avec `a` le porte-à-faux au nu du poteau.

## Glissement

Vérification indicative :

```txt
HEd ≤ μ × N
```

Cette formule ne remplace pas une vérification géotechnique complète.
