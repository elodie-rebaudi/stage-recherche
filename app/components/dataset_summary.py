import streamlit as st
import io
import pandas as pd

def show_dataset_summary(df: pd.DataFrame, name):
    st.subheader(f"Aperçu du {name}")

    # Dimensions
    st.markdown(f"- **Nombre de lignes** : {df.shape[0]}")
    st.markdown(f"- **Nombre de colonnes** : {df.shape[1]}")

    # Liste des colonnes
    with st.expander("Colonnes et types"):
        st.dataframe(df.dtypes.astype(str).rename("Type"))

    # df.info capturé
    with st.expander("Détails techniques"):
        buffer = io.StringIO()
        df.info(buf=buffer)
        s = buffer.getvalue()
        st.text(s)

    # Valeurs manquantes
    with st.expander("Valeurs manquantes par colonne"):
        missing = df.isnull().sum()
        st.dataframe(missing[missing > 0].rename("Valeurs manquantes"))

    # Statistiques numériques
    with st.expander("Statistiques descriptives (numériques)"):
        st.dataframe(df.describe())

    # Valeurs uniques pour colonnes non numériques
    with st.expander("Statistiques sur les colonnes non numériques"):
        cat_cols = df.select_dtypes(include=["object", "category", "bool"]).columns
        for col in cat_cols:
            st.markdown(f"**{col}**")
            st.dataframe(df[col].value_counts())
