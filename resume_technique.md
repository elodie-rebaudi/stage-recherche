# Résumé technique du dossier `app`

## 1. Structure du dossier et rôle des fichiers

- `main.py` : Point d'entrée principal, gère l'interface Streamlit, le chargement et la visualisation des données.
- `components/` : Composants réutilisables pour l’UI (ex : résumé du dataset).
- `logic/` : Fonctions de traitement et de visualisation des données.
    - `data_loader.py` : Chargement des datasets et sélection utilisateur.
    - `preprocessing.py` : Nettoyage, binarisation, suppression des valeurs rares.
    - `visualisation.py` : Filtres, choix des axes, génération des graphiques (bar, pie).
- `__pycache__/` : Fichiers compilés Python (à ignorer).

## 2. Fonctionnement général

1. **Chargement des données** : Les datasets sont lus depuis le dossier `datasets/` via `data_loader.py`.
2. **Prétraitement** : Nettoyage et transformation des colonnes (binarisation, suppression des valeurs rares, etc.) via `preprocessing.py`.
3. **Interface utilisateur** : Sélection du dataset, affichage du résumé, nettoyage interactif, visualisation personnalisée.
4. **Visualisation** : Graphiques générés avec Plotly et affichés dans Streamlit (`visualisation.py`).
## 3. Points clés du code et fonctions principales

- **Chargement** : `load_datasets()` lit les fichiers CSV et retourne un dictionnaire de DataFrames.
- **Sélection** : `get_user_choice()` permet à l'utilisateur de choisir le dataset à explorer.
- **Nettoyage** : `force_binary()` transforme les colonnes en binaire si possible ; `supprime_sous_represente()` filtre les lignes peu fréquentes.
- **Résumé** : `show_dataset_summary()` affiche dimensions, types, valeurs manquantes et stats descriptives.
- **Visualisation** :
    - `plot_bar()` : Barplot (comptes ou agrégations, normalisation possible).
    - `plot_pie()` : Pie chart (distribution ou agrégation).
    - `render_visualization()` : Orchestrateur pour afficher le graphique selon les choix utilisateur.
