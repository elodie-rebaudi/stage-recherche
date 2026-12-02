import streamlit as st
import pandas as pd 
import plotly.express as px
import os 

st.set_page_config(layout='wide')

#UPLOAD DATASET
def upload_datasets():
    return None

st.write("Upload a dataset (TODO)")

#LOAD DATASETS
def load_datasets():
    data_files = {
        "Embedded" : "datasets/brut/ASIt_examples_embedded_questions_220724.csv",
        "Main" : "datasets/brut/ASIt_examples_main_questions_220724.csv",
        # "Negation" : "datasets/brut/AIS_examples_negation_071123.csv",
        "ObjectClitics" : "datasets/brut/AIS_sample_object_clitics_161024.csv", #plus simple
        "Possessives" : "datasets/brut/AIS_sample_possessives_070824.csv", #plus simple
        # "EmbeddedSynthesis" : "datasets/brut/MS_synthesis_DFC_embedded_questions_160724.csv",
        # "MainSynthesis" : "datasets/brut/MS_synthesis_DFC_main_questions_160724.csv"
    }

    datasets = {}
    for name, path in data_files.items():
        if os.path.exists(path):
            datasets[name] = pd.read_csv(path, sep=";", encoding="latin1")
    return datasets


st.title("DATA PROCESSING")

left, right = st.columns(2, vertical_alignment="bottom")

datasets = load_datasets()
with left:
    dataset_name = st.selectbox("Choose a dataset", list(datasets.keys()))

df = datasets[dataset_name]

# "na" cleaning
#df.replace("na", 0, inplace=True)

cols = df.columns.tolist()

#SHOW DATASET
if right.toggle("Show dataset"): 
    st.write(df)

#GRAPHS

st.title("DATA VISUALISATION")

#REGION TABLE

region_table = df.groupby(['region']).agg(
    count_rows = ('region', 'size'),
    unique_sentences =('Sentence.id', 'nunique'),
    #unique_
)

left, right = st.columns(2, vertical_alignment="bottom")

if len(cols) < 2:
    st.warning("Not enough columns to graph.")
else:
    x_col = left.selectbox("Abscissa variable (X)", [col for col in cols], index=7)
    y_col = right.selectbox("Ordinate variable (Y)", [col for col in cols if col != x_col], index=13)

    fonctions = {
        "bar" : None,#px.bar(df, x=x_col, y=y_col, title=f"{y_col} by {x_col}"),
        "pie" : None
    }
 
    # DEPENDANT OF THE TYPE OF EACH VARIABLE
    graph_type = st.selectbox("Type of graph :", ["-", *fonctions.keys()])

    if graph_type != "-":
        fig = fonctions[graph_type]
        if graph_type == "pie":
            # Sélection des valeurs possibles pour le filtre
            values = df[x_col].dropna().unique().tolist()
            values.insert(0, "all")  # Ajoute "all" au début

            selected_area = st.selectbox(f"Filtrer par {x_col}", values)

            # Comptage des occurrences de y_col pour chaque x_col
            count_df = df.groupby([x_col, y_col]).size().reset_index(name="count")

            # Filtrage si nécessaire
            if selected_area != "all":
                filtered_df = count_df[count_df[x_col] == selected_area]
            else:
                filtered_df = count_df  # Pas de filtre, on garde tout

            # Tracer le camembert
            fig = px.pie(filtered_df, values="count", names=y_col, title=f"{y_col} par {x_col}")

        elif graph_type == "bar":
            try:
                # Nettoyage
                df[y_col] = df[y_col].replace({'na': 0, '1': 1, '0': 0})

                # Moyenne par groupe
                grouped_df = df.groupby(x_col)[y_col].mean().reset_index()

                # Tracer le bar chart
                fig = px.bar(grouped_df, x=x_col, y=y_col, title=f"Moyenne de {y_col} par {x_col}")

            except ValueError:
                st.error("Impossible de convertir les valeurs de la colonne en int.")

        graph = st.checkbox("Graph")
        if graph : st.plotly_chart(fig)


