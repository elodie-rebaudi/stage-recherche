import streamlit as st
import pandas as pd
import plotly.express as px

# ---------- Filtres ----------

def filter_panel(df: pd.DataFrame, key_prefix="viz") -> pd.DataFrame:
    """
    Petit panneau de filtres :
    - choisir une colonne de filtre (ou 'Aucun')
    - choisir une ou plusieurs valeurs sur cette colonne
    Retourne un df FILTRÉ (copie).
    """
    if df is None or df.empty:
        return df

    cols = list(df.columns)
    filter_col = st.selectbox(
        "Filtrer par colonne",
        options=["Aucun"] + cols,
        index=0,
        key=f"{key_prefix}_filter_col",
    )

    dfw = df.copy()
    if filter_col != "Aucun":
        # valeurs uniques (en str pour stabilité UI)
        vals = dfw[filter_col].dropna().astype(str).unique().tolist()
        sel = st.multiselect(
            f"Valeurs à garder dans {filter_col}",
            options=sorted(vals),
            default=sorted(vals),  # par défaut tout sélectionné
            key=f"{key_prefix}_filter_values",
        )
        if sel:  # si liste vide → filtre none
            dfw = dfw[dfw[filter_col].astype(str).isin(sel)]

    return dfw

# ---------- Sélecteurs (X, Y) ----------

def suggest_axis(df: pd.DataFrame):
    """
    Suggère X (catégoriel si possible) et Y (numérique si possible).
    Retourne (x_col, y_col, is_y_numeric).
    """
    cols = list(df.columns)
    numeric_cols = df.select_dtypes(include=["number", "bool"]).columns.tolist()
    non_numeric_cols = [c for c in cols if c not in numeric_cols]

    # Par défaut: X catégoriel si dispo, sinon 1ère colonne
    x_default = non_numeric_cols[0] if non_numeric_cols else cols[0]
    # Par défaut: Y numérique si dispo (différent de X), sinon 1re autre colonne
    y_candidates = [c for c in cols if c != x_default]
    y_default = next((c for c in y_candidates if c in numeric_cols), y_candidates[0])

    left, right = st.columns(2, vertical_alignment="bottom")
    x_col = left.selectbox(
        "Abscisse (X)",
        options=cols,
        index=cols.index(x_default),
        key="viz_x_col",
    )

    y_candidates = [c for c in cols if c != x_col]
    # Si possible une numérique, sinon la première dispo
    y_default = next((c for c in y_candidates if c in numeric_cols), y_candidates[0])
    y_col = right.selectbox(
        "Ordonnée (Y)",
        options=y_candidates,
        index=y_candidates.index(y_default),
        key="viz_y_col",
    )

    is_y_numeric = pd.api.types.is_numeric_dtype(df[y_col])
    return x_col, y_col, is_y_numeric


# ---------- Choix du type de graphe ----------

def choose_chart_type():
    """
    Choix du type de graphe. Renvoie "bar" | "pie" | None.
    """
    graph_type = st.selectbox(
        "Type de graphique",
        ["-", "bar", "pie"],
        index=0,
        key="viz_chart_type",
    )
    return None if graph_type == "-" else graph_type


def choose_groupby(df: pd.DataFrame, exclude: list[str]):
    """
    Choix d'une colonne de groupage (optionnelle) distincte de X/Y.
    Utile surtout pour barplot (barres groupées/empilées).
    """
    candidates = [c for c in df.columns if c not in exclude]
    group_col = st.selectbox("Groupby (optionnel)", ["Aucun"] + candidates, index=0, key="viz_groupby")
    return None if group_col == "Aucun" else group_col

# ---------- Bar Plot ----------

def plot_bar(df: pd.DataFrame, x_col: str, y_col: str):
    """
    Si Y numérique: agrégation (moyenne/somme/compte) par X.
    Si Y non numérique: comptage des (X, Y) → barres groupées.
    """
    dfw = df.copy()

    is_y_numeric = pd.api.types.is_numeric_dtype(dfw[y_col])

    left, right = st.columns(2)
    if is_y_numeric:
        with left : agg = st.selectbox("Agrégation", ["fréquence", "somme", "compte"], index=0, key="viz_bar_agg")
        y_numeric = pd.to_numeric(dfw[y_col], errors="coerce")

        if agg == "fréquence":
            data = dfw.assign(_y=y_numeric).groupby(x_col, dropna=False)["_y"].mean().reset_index()
        elif agg == "somme":
            data = dfw.assign(_y=y_numeric).groupby(x_col, dropna=False)["_y"].sum().reset_index()
        else:  # compte = nombre de valeurs non nulles de y par X
            data = dfw.assign(_y=y_numeric.notna().astype(int)).groupby(x_col, dropna=False)["_y"].sum().reset_index()

        data.rename(columns={"_y": y_col}, inplace=True)
        fig = px.bar(
            data,
            x=x_col,
            y=y_col,
            title=f"{agg.capitalize()} de {y_col} par {x_col}",
        )
        st.plotly_chart(fig, use_container_width=True)

    else:
        # Y catégoriel → comptage des couples (X,Y)

        dfw = dfw.dropna(subset=[x_col, y_col])  # on enlève les NA pour le comptage
        counts = (
            dfw
            .assign(_x=dfw[x_col].astype(str), _y=dfw[y_col].astype(str))
            .groupby(["_x", "_y"])
            .size()
            .reset_index(name="count")
        )
        
        # Ajout d'une colonne 'total' = somme des counts pour chaque _x
        counts["total"] = counts.groupby("_x")["count"].transform("sum")

        # Normalisation
        counts["normalized"] = counts["count"] / counts["total"]

        st.write()

        fig = px.bar(
            counts,
            x="_x",
            y="normalized",
            color="_y",
            barmode="group",
            title=f"Comptage de {y_col} par {x_col}",
            labels={"_x": x_col, "_y": y_col},
        )
        st.plotly_chart(fig, use_container_width=True)


# ---------- Pie Plot ----------

def plot_pie(df: pd.DataFrame, x_col: str, y_col: str):
    """
    Si Y catégoriel: pie sur la distribution de Y, avec filtre optionnel sur X.
    Si Y numérique: pie d'une agrégation de Y par X (fréquence/somme).
    """
    dfw = df.copy()
    is_y_numeric = pd.api.types.is_numeric_dtype(dfw[y_col])

    if not is_y_numeric:
        # Filtrer par X (optionnel)
        filter_values = ["Toutes"] + sorted([str(v) for v in dfw[x_col].dropna().unique().tolist()])
        selected_filter = st.selectbox(f"Filtrer par {x_col}", filter_values, key="viz_pie_filter_cat")

        if selected_filter != "Toutes":
            dfw = dfw[dfw[x_col].astype(str) == selected_filter]

        counts = dfw[y_col].astype(str).value_counts(dropna=True).reset_index()
        counts.columns = [y_col, "count"]

        title_suffix = "" if selected_filter == "Toutes" else f" (filtré: {x_col}={selected_filter})"
        fig = px.pie(
            counts,
            names=y_col,
            values="count",
            title=f"Répartition de {y_col}{title_suffix}",
        )
        st.plotly_chart(fig, use_container_width=True)

    else:
        dfw = dfw.dropna(subset=[x_col, y_col])  # on enlève les NA pour l'agrégation
        # Y numérique → agrégation par X
        agg = st.selectbox("Agrégation", ["fréquence", "somme"], index=0, key="viz_pie_agg_num")
        y_numeric = pd.to_numeric(dfw[y_col], errors="coerce")

        if agg == "fréquence":
            data = dfw.assign(_y=y_numeric).groupby(x_col, dropna=False)["_y"].mean().reset_index()
        else:
            data = dfw.assign(_y=y_numeric).groupby(x_col, dropna=False)["_y"].sum().reset_index()

        data.rename(columns={"_y": y_col}, inplace=True)

        fig = px.pie(
            data,
            names=x_col,
            values=y_col,
            title=f"{agg.capitalize()} de {y_col} par {x_col}",
        )
        st.plotly_chart(fig, use_container_width=True)

# ---------- Orchestrateur (petite fonction) ----------

def render_visualization(df):
    """
    Orchestration légère : choix axes → choix type → rendu.
    Gère les cas vides/minimaux et ne modifie jamais df.
    """
    if df is None or df.empty:
        st.warning("Aucun dataset chargé.")
        return

    if len(df.columns) < 2:
        st.warning("Pas assez de colonnes pour tracer un graphique (au moins 2 nécessaires).")
        return

    # 1) Filtres
    st.subheader("Filtres")
    df_filtered = filter_panel(df, key_prefix="viz")

    # 2) Choix axes + type
    st.subheader("Paramètres du graphe")
    x_col, y_col, _ = suggest_axis(df_filtered)
    chart_type = choose_chart_type()
    if chart_type is None:
        st.info("Choisis un type de graphique pour afficher le graphe.")
        return

    # 3) Graphe
    st.subheader("Graphique")
    if chart_type == "bar":
        plot_bar(df_filtered, x_col, y_col)
    elif chart_type == "pie":
        plot_pie(df_filtered, x_col, y_col)

    # x_col, y_col, _ = suggest_axis(df) 
    # left, right = st.columns(2)
    # with left :chart_type = choose_chart_type()
    # if chart_type is None:
    #     st.info("Choisis un type de graphique pour continuer.")
    #     return

    # if chart_type == "bar":
    #     plot_bar(df, x_col, y_col)
    # elif chart_type == "pie":
    #     plot_pie(df, x_col, y_col)