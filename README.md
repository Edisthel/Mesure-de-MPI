Mesure-de-MPI
# Analyse de la pauvreté multidimensionnelle

Application Streamlit et Plotly pour repérer les zones les plus critiques selon l’indice de pauvreté multidimensionnelle (IPM), en milieu urbain et rural, dans 102 pays.

## Fonctionnalités

- Filtres par pays, milieu et IPM minimal
- Indicateurs clés
- Classement des zones les plus critiques
- Graphique incidence et intensité
- Écart entre rural et urbain
- Onglet « Données » avec export CSV
- Import optionnel d’un CSV régional pour les priorités sectorielles

## Installation

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Structure

```
.
├── app.py
├── requirements.txt
├── MPI_national.csv
├── README.md
└── .streamlit/
    └── config.toml    # thème sombre
```

## Données

Source : Oxford Poverty and Human Development Initiative (OPHI), [Multidimensional Poverty Measures](https://www.kaggle.com/datasets/ophi/mpi).

| Indicateur | Signification |
|---|---|
| IPM | Incidence × intensité (de 0 à 1) |
| Incidence | Part de la population en pauvreté multidimensionnelle (%) |
| Intensité | Part moyenne des privations chez les personnes pauvres (%) |

## Format du CSV régional

Colonnes : `Pays`, `Région`, `IPM`, `Santé`, `Éducation`, `Infrastructures de base`.

Les trois dernières sont les contributions à l’IPM en % (total : 100). Pour que le filtre Pays fonctionne, les noms de pays doivent être identiques à ceux du fichier national.

## Limites

- Le fichier fourni ne contient ni régions ni détail par secteur.
- Les médianes ne sont pas pondérées par la population.
- L’année des enquêtes n’est pas indiquée dans le fichier.

## Auteur

Projet réalisé avec l’aide de Claude. *(Ajoutez votre nom et votre contact.)*
