# pyright: reportMissingTypeStubs=false

import streamlit as st
import pandas as pd
import plotly.express as px

def filter_by_time(df, start_date, end_date):
    """Filter transactions by selected time range."""
    return df[(df["Transaction Date"] >= start_date) & (df["Transaction Date"] <= end_date)]

def dashboard(df: pd.DataFrame):
    """Displays the main dashboard."""
    st.sidebar.subheader("📅 Time Range")
    start_date = st.sidebar.date_input("Start Date", df["Transaction Date"].min())
    end_date = st.sidebar.date_input("End Date", df["Transaction Date"].max())

    filtered_df = filter_by_time(df, pd.to_datetime(start_date), pd.to_datetime(end_date)).copy()

    if filtered_df.empty:
        st.warning("No transactions found for the selected time range.")
        return

    # --- Metrics ---
    total_expenses = filtered_df["Debit"].sum()
    total_Income = filtered_df["Credit"].sum()
    net_flow = total_Income - total_expenses

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Expenses", f"₹{total_expenses:,.2f}")
    col2.metric("Total Income", f"₹{total_Income:,.2f}")
    col3.metric("Net Flow", f"₹{net_flow:,.2f}")

    # --- Charts ---
    st.subheader("📊 Spending vs. Income")
    spending_saving_df = pd.DataFrame({
        "Category": ["Expenses", "Income"],
        "Amount": [total_expenses, total_Income]
    })
    fig = px.bar(spending_saving_df, x="Category", y="Amount", color="Category",
                 color_discrete_map={"Expenses": "#EC7063", "Income": "#58D68D"})
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("🍽️ Expense Categories (Mock)")
    categories = ["Food", "Transport", "Shopping", "Utilities", "Entertainment", "Other"]
    filtered_df["Mock Category"] = [categories[i % len(categories)] for i in range(len(filtered_df))]
    expense_by_cat = filtered_df.groupby("Mock Category")["Debit"].sum().reset_index()
    fig2 = px.pie(expense_by_cat, values="Debit", names="Mock Category", title="Expense Distribution")
    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("📈 Spending Trends Over Time")
    monthly_data = filtered_df.set_index("Transaction Date").groupby(pd.Grouper(freq='M')).agg({"Debit": "sum", "Credit": "sum"})
    monthly_data = monthly_data.rename(columns={"Debit": "Expenses", "Credit": "Income"})
    st.line_chart(monthly_data)

    # --- Raw Data ---
    st.subheader("📄 Transaction Data")
    st.dataframe(filtered_df)

    # --- Export Options ---
    st.sidebar.subheader("📤 Export")
    if st.sidebar.button("Export Data as CSV"):
        csv = filtered_df.to_csv(index=False)
        st.sidebar.download_button(
            label="Download CSV",
            data=csv,
            file_name="filtered_transactions.csv",
            mime="text/csv",
        )