import streamlit as st
import pandas as pd

@st.cache_data
def load_data(uploaded_file=None) -> pd.DataFrame:
    """Loads and merges transaction data from an Excel file."""
    if uploaded_file is not None:
        try:
            dbs_df = pd.DataFrame(pd.read_excel(uploaded_file, sheet_name="DBS"))
            indus_df = pd.DataFrame(pd.read_excel(uploaded_file, sheet_name="Indus"))
        except Exception as e:
            st.error(f"Error reading the uploaded Excel file: {e}")
            return pd.DataFrame()
    else:
        try:
            dbs_df = pd.DataFrame(pd.read_excel("Transactions.xlsx", sheet_name="DBS"))
            indus_df = pd.DataFrame(pd.read_excel("Transactions.xlsx", sheet_name="Indus"))
        except FileNotFoundError:
            # This is expected when deployed, so we don't show an error,
            # but return an empty dataframe. The app will prompt for upload.
            return pd.DataFrame()

    dbs_df["Account"] = "DBS"
    indus_df["Account"] = "Indus"

    df = pd.concat([dbs_df, indus_df], ignore_index=True)
    df["Transaction Date"] = pd.to_datetime(df["Transaction Date"])
    return df