import streamlit as st
import pandas as pd
import sqlite3
from pathlib import Path
import matplotlib.pyplot as plt

st.title("Loan Risk Analytics Dashboard")
st.set_page_config(
    page_title="Loan Risk Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)
st.write("An interactive analysis of 9578 historical loan repayment trends. Presented by Shreyas Choudhury")

@st.cache_data(show_spinner="Loading historical loans…")
def load_loans():
    # Use the local SQLite database when available.
    if Path("loans.db").exists():
        database = sqlite3.connect("loans.db")
        try:
            if database.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='lending_club'").fetchone():
                return pd.read_sql_query("SELECT * FROM lending_club", database)
        finally:
            database.close()

    # Streamlit Cloud starts without the generated database.
    source = "https://raw.githubusercontent.com/tdanimals/Lending-Club-Project/9f4311460a15e07300d0ee046ee93104891bcd08/loan_data.csv"
    loans = pd.read_csv(source)
    loans["fico_rating"] = pd.cut(loans["fico"], [299, 579, 669, 739, 799, 850],
                                  labels=["Poor", "Fair", "Good", "Very Good", "Exceptional"])
    loans["dti_rating"] = pd.cut(loans["dti"], [0, 5, 10, 15, 20, 25, 30], include_lowest=True,
                                 labels=["Very Low", "Low", "Moderate", "Elevated", "High", "Very High"])
    loans["interest_rating"] = pd.cut(loans["int.rate"], [0, .08, .12, .16, .20, .25],
                                      labels=["Very Low", "Low", "Moderate", "High", "Very High"])
    return loans


data = load_loans()

st.sidebar.header("Filters")

options = ["All"] + sorted(data["purpose"].unique())

choice = st.sidebar.selectbox("Loan Purpose", options)

if choice != "All":
    data = data[data["purpose"] == choice]

rating_order = ["Poor", "Fair", "Good", "Very Good", "Exceptional"]
rating_options = ["All"]
for rating in rating_order:
    if rating in data["fico_rating"].values:
        rating_options.append(rating)

rating_choice = st.sidebar.selectbox("Credit Rating", rating_options)

if rating_choice != "All":
    data = data[data["fico_rating"] == rating_choice]

col1, col2, col3 = st.columns(3)

interest_range = st.sidebar.slider(
    "Interest Rate (%)",
    min_value=0.0,
    max_value=25.0,
    value=(0.0, 25.0)
)
minimum_interest, maximum_interest = interest_range

dti_range = st.sidebar.slider(
    "DTI (%)",
    min_value=0.0,
    max_value=30.0,
    value=(0.0, 30.0)
)

minimum_dti, maximum_dti = dti_range

data = data[data["int.rate"].between(
    minimum_interest / 100,
    maximum_interest / 100
)]

data=data[data["dti"].between(
    minimum_dti ,
    maximum_dti 
          )]

if data.empty:
    st.warning("No loans match your selected filters.")
    st.stop()


col1.metric("Total Loans", f"{len(data):,}", border=True)

col2.metric("Non-Repayment Rate",
            f"{data['not.fully.paid'].mean() * 100:.2f}%",
            border=True)

col3.metric("Average FICO Score",
            f"{data['fico'].mean():.2f}",
            border=True)

purpose_risk = data.groupby("purpose")["not.fully.paid"].mean()*100

fico_risk = data.groupby("fico_rating")["not.fully.paid"].mean() * 100
fico_risk = fico_risk.reindex(rating_order).dropna()

left, right = st.columns(2)
left.subheader("Non-Repayment Rate by Loan Purpose")

fig, ax = plt.subplots(figsize=(10, 5))

purpose_risk.sort_values(ascending=False).plot(
    kind="bar",
    color="steelblue",
    edgecolor="black",
    ax=ax
)

ax.set_xlabel("Loan Purpose")
ax.set_ylabel("Non-Repayment Rate (%)")
ax.tick_params(axis="x", rotation=30)
ax.grid(axis="y", alpha=0.3)

left.pyplot(fig)
plt.close(fig)

right.subheader("Non-Repayment Rate by Credit Rating")

fig, ax = plt.subplots(figsize=(10, 5))
fico_risk.plot(
    kind="bar",
    color="steelblue",
    edgecolor="black",
    ax=ax
)

ax.set_xlabel("Credit Rating")
ax.set_ylabel("Non-Repayment Rate (%)")
ax.tick_params(axis="x", rotation=30)
ax.grid(axis="y", alpha=0.3)

right.pyplot(fig)
plt.close(fig)

## next graph

bottom_left, bottom_right = st.columns(2)

interest_risk = data.groupby("interest_rating")["not.fully.paid"].mean() * 100

interest_risk = interest_risk.reindex(
    ["Very Low", "Low", "Moderate", "High", "Very High"]
)

dti_risk = data.groupby("dti_rating")["not.fully.paid"].mean() * 100

dti_risk = dti_risk.reindex(
    ["Very Low", "Low", "Moderate", "Elevated", "High", "Very High"]
)

bottom_left.subheader("Interest Rate Risk")

fig, ax = plt.subplots(figsize=(10, 5))

interest_risk.plot(
    kind="line",
    color="darkorange",
    marker="o",
    linewidth=3,
    markersize=8,
    ax=ax
)

ax.set_xlabel("Interest Rate Category")
ax.set_ylabel("Non-Repayment Rate (%)")
ax.grid(axis="y", alpha=0.3)

bottom_left.pyplot(fig)
plt.close(fig)

bottom_right.subheader("DTI Risk")

fig, ax = plt.subplots(figsize=(10, 5))

dti_risk.plot(
    kind="line",
    color="darkgreen",
    marker="o",
    linewidth=3,
    markersize=8,
    ax=ax
)

ax.set_xlabel("Debt-To-Income Ratio Category")
ax.set_ylabel("Non-Repayment Rate (%)")
ax.grid(axis="y", alpha=0.3)

bottom_right.pyplot(fig)


plt.close(fig)

st.divider()
st.subheader("Key Findings")

if len(purpose_risk) > 1:

    highest_risk = purpose_risk.idxmax()
    lowest_risk = purpose_risk.idxmin()

    st.write(f"Highest risk: {highest_risk} ({purpose_risk.max():.2f}%)")

    st.write(f"Lowest risk: {lowest_risk} ({purpose_risk.min():.2f}%)")

else:
    st.write("Select multiple loan purposes to compare repayment risk.")

st.divider()

st.subheader("Explore Loan Data")

st.dataframe(data, width="stretch", hide_index=True)

csv = data.to_csv(index=False)

st.download_button(
    label="Download Filtered Loan Data",
    data=csv,
    file_name="filtered_loans.csv",
    mime="text/csv"
)
