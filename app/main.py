import streamlit as st
from logic.data_loader import load_datasets, get_user_choice
from logic.preprocessing import supprime_sous_represente, force_binary, change_type_colonne
from components.dataset_summary import show_dataset_summary
from logic.visualisation import render_visualization

st.set_page_config(layout="wide")

def main():
    datasets = load_datasets()
    if not datasets:
        st.error("Aucun dataset trouvé (datasets/brut/...). Lance depuis la racine du projet.")
        return

    # 1) Sélection du dataset
    dataset_name = get_user_choice(datasets)

    # 2) Init du session_state la première fois ou quand on change de dataset
    if "dataset_name" not in st.session_state or st.session_state.dataset_name != dataset_name:
        st.session_state.dataset_name = dataset_name
        st.session_state.df = force_binary(datasets[dataset_name])
        st.session_state.df_cleaned = st.session_state.df.copy()

    # 3) Onglets
    tab1, tab2, tab3 = st.tabs(["Dataset", "Modification", "Visualisation"])

    with tab1:
        st.header("DATASET")
        if st.toggle("Show dataset", key="show_dataset"):
            st.write(st.session_state.df)

        left, right = st.columns(2)
        with left:
            show_dataset_summary(st.session_state.df, "dataset")
        with right:
            show_dataset_summary(st.session_state.df_cleaned, "dataset modifié")

        # Bouton reset pratique quand tu t'es un peu trop amusée à supprimer des trucs
        if st.button("Réinitialiser les modifications", type="secondary"):
            st.session_state.df_cleaned = st.session_state.df.copy()
            st.toast("Modifs réinitialisées.")

    with tab2:
        st.header("ACTIONS")
        col1, col2 = st.columns(2, vertical_alignment="top")

        with col1:
            # Cette fonction renvoie un df éventuellement modifié quand tu cliques sur son bouton
            st.session_state.df_cleaned = supprime_sous_represente(st.session_state.df_cleaned)

        with col2:
            # Idem: on réaffecte au session_state
            st.session_state.df_cleaned = change_type_colonne(st.session_state.df_cleaned)

    with tab3:
        st.header("VISUALISATION")
        render_visualization(st.session_state.df_cleaned)

if __name__ == "__main__":
    main()















    
# import streamlit as st
# from logic.data_loader import load_datasets
# from logic.data_loader import get_user_choice
# from logic.preprocessing import supprime_sous_represente
# from components.dataset_summary import show_dataset_summary
# from logic.preprocessing import force_binary
# from logic.visualisation import render_visualization
# from logic.preprocessing import change_type_colonne

# st.set_page_config(layout='wide')

# def main():

#     # left, right = st.columns(2)

#     # datasets = load_datasets()
#     # with left : df = get_user_choice(datasets)

#     # # --- Initialisation dans le session_state ---
#     # if "df" not in st.session_state :
#     #     st.session_state.df = df
#     #     st.session_state.df = force_binary(st.session_state.df)

#     # if "df_cleaned" not in st.session_state:
#     #     st.session_state.df_cleaned = st.session_state.df.copy()

#     datasets = load_datasets()
#     dataset_name = get_user_choice(datasets)

#     df = force_binary(datasets[dataset_name])
#     df_cleaned = df.copy()

#     # --- Création des tabs ---
#     tab1, tab2, tab3 = st.tabs(["Dataset", "Modification", "Visualisation"])

#     with tab1:
#         st.header("DATASET")

#         if st.toggle("Show dataset", key=1):
#             st.write(df)
        
#         left, right = st.columns(2)
#         with left : show_dataset_summary(df, "dataset")
#         with right : show_dataset_summary(df_cleaned, "dataset modifié")

#     with tab2:
#         #st.write(df.describe())
#         st.header("ACTIONS")

#         col1, col2, col3, col4 = st.columns(4, vertical_alignment="top")
#         with col1:
#             df_cleaned = supprime_sous_represente(df_cleaned)
#         with col2:
#             df_cleaned = change_type_colonne(df_cleaned)


#     with tab3:
#         st.header("VISUALISATION")
#         render_visualization(df_cleaned)
        

    
#     # datasets = load_datasets()
#     # df = get_user_choice(datasets)
#     # df = force_binary(df)
#     # df_cleaned = df.copy()

#     # tab1, tab2, tab3 = st.tabs(["Dataset", "Modification", "Visualisation"])

#     # with tab1 :
#     #     st.write("DATASET")
#     #     if st.toggle("Show dataset", key=1): 
#     #         st.write(df)
#     #     if df is not None:
#     #         show_dataset_summary(df)
#     #     if df_cleaned is not None :
#     #         show_dataset_summary(df_cleaned)
    
#     # with tab2 : 
#     #     st.write(df.head())
#     #     st.write("ACTIONS")
#     #     col1, col2, col3, col4 = st.columns(4, vertical_alignment="bottom")
#     #     with col1 :
#     #         df_cleaned = supprime_sous_represente(df)
            
#     # modified_df = delete_cols(df)

#     # if st.toggle("Show dataset", key=2): 
#     #     st.write(modified_df)

#     # left, right = st.columns(2)
#     # left.page_link("pages/1_Modification.py", label = "Modify dataset", )
#     # right.page_link("pages/2_Visualisation.py", label = "Visualise dataset")

# if __name__ == "__main__":
#     main()

