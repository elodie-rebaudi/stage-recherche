import pandas as pd
import streamlit as st
import os

def get_user_choice(datasets): 
    dataset_name = st.selectbox(
        "Choose a dataset", list(datasets.keys()), key="dataset_select"
    )
    return dataset_name

def load_datasets():
    data_files = {
        "Embedded" : "datasets/brut/ASIt_examples_embedded_questions_220724.csv",
        "Main" : "datasets/brut/ASIt_examples_main_questions_220724.csv"
    }

    datasets = {}
    for name, path in data_files.items():
        if os.path.exists(path):
            datasets[name] = pd.read_csv(path, sep=";", encoding="latin1")
    return datasets

#def load_dataset(name):
    