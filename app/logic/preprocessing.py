import pandas as pd
import streamlit as st 


def force_binary(df, seuil=0.8):
    df_cleaned = df.copy()

    for col in df_cleaned.columns:
        try:
            # Nettoyage préliminaire : retirer espaces, apostrophes
            col_cleaned = df_cleaned[col].astype(str).str.strip().str.replace("'", "", regex=False)

            # Remplacer les représentations de valeurs manquantes
            col_cleaned = col_cleaned.replace([None, "None", "none", "NULL", "NaN", "nan"], pd.NA)

            # Compter combien de valeurs sont valides (0 ou 1)
            valides = col_cleaned[col_cleaned.isin(["0", "1"])]
            nb_valides = col_cleaned.notna().sum()

            if nb_valides == 0: 
                continue

            ratio_valides = len(valides) / nb_valides

            if ratio_valides >= seuil:
                # Remplace les valeurs invalides par NaN
                col_cleaned = col_cleaned.where(col_cleaned.isin(["0", "1"]), pd.NA)
                
                # Conversion en entiers avec gestion des valeurs manquantes
                df_cleaned[col] = col_cleaned.astype("Int64")  # Int64 permet les NaN
        except Exception as e:
            # Ignore les colonnes qui ne peuvent pas être converties
            pass

    return df_cleaned


def supprime_sous_represente(df: pd.DataFrame, label="Colonnes à filtrer") -> pd.DataFrame:
    st.subheader("Suppression des lignes sous-représentées")

    # Choix des colonnes 
    colonnes_cibles = st.multiselect(label, df.columns.tolist())

    # Entrée du seuil en pourcentage
    seuil_pct = st.number_input("Pourcentage seuil (par rapport au max de chaque colonne)", min_value=0, max_value=100, value=20)
    seuil_fraction = seuil_pct / 100

    if st.button("Nettoyer les lignes"):
        df_cleaned = df.copy()

        for col in colonnes_cibles:

            freqs = df_cleaned[col].value_counts()
            maximum = freqs.max()
            
            st.write(col, ": max = ", maximum)

            seuil = seuil_fraction*maximum

            # Valeurs sous-représentées
            valeurs_a_supprimer = freqs[freqs < seuil].index.tolist()

            # Supprimer les lignes correspondantes
            df_cleaned = df_cleaned[~df_cleaned[col].isin(valeurs_a_supprimer)]

        nb_supprimees = df.shape[0] - df_cleaned.shape[0]
        st.success(f"✅ {nb_supprimees} ligne(s) supprimée(s).")
        st.dataframe(df_cleaned)

        return df_cleaned

    return df  # Si on n'a pas encore cliqué, on retourne l'original

    
def change_type_colonne(df):
    """
    Interface Streamlit pour changer manuellement le type d'une colonne dans st.session_state[df_key].
    Les valeurs non convertibles deviennent NaN (sauf pour str où elles restent inchangées).
    """
    st.subheader("Changement de type de colonne")

    if df.empty:
        st.warning("Le dataset est vide.")
        return

    # Sélection de la colonne à modifier
    col_to_change = st.selectbox(
        "Choisir la colonne à convertir",
        options=list(df.columns),
        key="dtype_col_select"
    )

    # Types disponibles
    type_options = {
        "string": "str",
        "entier (int)": "int",
        "flottant (float)": "float",
        "booléen": "bool"
    }
    chosen_type_label = st.selectbox(
        "Nouveau type de données",
        options=list(type_options.keys()),
        key="dtype_type_select"
    )
    chosen_type = type_options[chosen_type_label]

    if st.button("Convertir la colonne", key="dtype_convert_button"):
        try:
            if chosen_type == "str":
                df[col_to_change] = df[col_to_change].astype(str)

            elif chosen_type == "bool":
                df[col_to_change] = df[col_to_change].astype(bool)

            else:
                # Conversion numérique avec gestion des erreurs → NaN si impossible
                df[col_to_change] = pd.to_numeric(
                    df[col_to_change], errors="coerce"
                ).astype(chosen_type)

            st.success(f"Colonne '{col_to_change}' convertie en {chosen_type_label}.")
            
        except Exception as e:
            st.error(f"Erreur lors de la conversion : {e}")

    return df
    