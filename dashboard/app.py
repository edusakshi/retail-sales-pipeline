"""Run after run_local.py:  streamlit run dashboard/app.py"""
from pathlib import Path

import pandas as pd
import streamlit as st

DATA = Path(__file__).resolve().parents[1] / "output" / "dashboard"

fact, dates, customers, products = (
    pd.read_csv(DATA / f"{n}.csv") for n in ("fact_sales", "dim_date", "dim_customer", "dim_product"))
df = fact.merge(dates, on="date_key").merge(customers, on="customer_id").merge(
    products[["product_id", "product_name", "category"]], on="product_id")

st.title("Retail Sales Dashboard")
st.caption("Synthetic data")
city = st.selectbox("City", ["All"] + sorted(df["city"].unique()))
if city != "All":
    df = df[df["city"] == city]

a, b, c = st.columns(3)
a.metric("Revenue (₹)", f"{df['sales_amount'].sum():,.0f}")
b.metric("Orders", f"{len(df):,}")
c.metric("Units", f"{df['quantity'].sum():,}")

st.subheader("Revenue by month")
st.line_chart(df.groupby("month")["sales_amount"].sum())
st.subheader("Revenue by product")
st.bar_chart(df.groupby("product_name")["sales_amount"].sum())
st.subheader("Revenue by category")
st.bar_chart(df.groupby("category")["sales_amount"].sum())
