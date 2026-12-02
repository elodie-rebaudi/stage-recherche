import streamlit as st
import pandas as pd 
import plotly.express as px
import os 

#LOAD DATASETS
def load_datasets(question_type):
    if question_type == 'Embedded':
        data_files = {
            'Linguistic Area' : 'datasets/new/embedded_by_area.csv',
            'Region' : 'datasets/new/embedded_by_region.csv'
        }
    elif question_type == 'Main':
        data_files = {
            'Linguistic Area' : 'datasets/new/main_by_area.csv',
            'Region' : 'datasets/new/main_by_region.csv'
        }

    datasets = {}
    for name, path in data_files.items():
        if os.path.exists(path):
            datasets[name] = pd.read_csv(path, sep=";", encoding="latin1")
    return datasets

# USER INTERFACE
st.title("MAIN AND EMBEDDED QUESTIONS")

question_type = st.selectbox("Question type : ", ('Embedded', 'Main'),)
datasets = load_datasets(question_type)
dataset_name = st.selectbox("Choose a dataset", list(datasets.keys()))

df = datasets[dataset_name]
st.write("Preview of the dataset :", df.head())

cols = df.columns.tolist()

if len(cols) < 2:
    st.warning("Not enough columns to graph.")
else:
    x_col = cols[0]
    y_col = st.selectbox("Ordinate variable (Y)", [col for col in cols if col != x_col])

    fig = px.bar(df, x=x_col, y=y_col, title=f"{y_col} by {x_col}")
    
    st.plotly_chart(fig)
