import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

database = sqlite3.connect("loans.db")
controller = database.cursor()

controller.execute("""
    CREATE TABLE IF NOT EXISTS loans (
        id INTEGER PRIMARY KEY,
        income INTEGER,
        loan_amount INTEGER,
        credit_score INTEGER,
        defaulted INTEGER
    )
""")

database.commit()

data = pd.read_csv("lending_club.csv")

print(data.head())

print(data.shape)
print(data.columns)
print(data.info())

print(data["not.fully.paid"].sum())
print(data["not.fully.paid"].value_counts()[0])

non_repayment_rate = data["not.fully.paid"].mean()*100

data["fico_rating"] = pd.cut(
    data["fico"],
    bins=[299, 579, 669, 739, 799, 850],
    labels=["Poor", "Fair", "Good", "Very Good", "Exceptional"]
)

data["dti_rating"] = pd.cut(
    data["dti"],
    bins=[0,5, 10, 15, 20, 25, 30],
    labels=["Very Low", "Low", "Moderate", "Elevated", "High", "Very High"],
     include_lowest=True
)

data["interest_rating"] = pd.cut(
    data["int.rate"],
    bins=[0, 0.08, 0.12, 0.16, 0.20, 0.25 ],
    labels=["Very Low", "Low", "Moderate", "High", "Very High"]
    
    )
print(f"The non-repayment rate is {non_repayment_rate}%")
print(data["purpose"].value_counts()) #finds the number of

purpose_risk = data.groupby("purpose")["not.fully.paid"].mean() * 100

print(purpose_risk.sort_values(ascending=False).round(2)) 

print(data["dti"].min())
print(data["dti"].max())
print(data["dti"].mean())

dti_risk = data.groupby("dti_rating", observed=True)["not.fully.paid"].mean() * 100
print(dti_risk.round(2))

print(data["fico"].max)
print(data["fico"].min)
print(data["fico"].mean)

fico_risk = data.groupby("fico_rating", observed=True)["not.fully.paid"].mean() * 100
print(fico_risk.round(2))

interest_risk = data.groupby("interest_rating", observed =True)["not.fully.paid"].mean()*100
print(interest_risk.round(2))

data.to_sql("lending_club", database, if_exists="replace", index=False)
controller.execute("SELECT * FROM lending_club LIMIT 5")

print(controller.fetchall())
print(data.head())

controller.execute("""
SELECT AVG("not.fully.paid") *100
FROM lending_club """)



controller.execute("""
SELECT purpose, AVG("not.fully.paid")*100 AS risk 
FROM lending_club
GROUP BY purpose
ORDER BY risk desc
""")

print(controller.fetchall())

fig, axes = plt.subplots(2, 2, figsize=(16, 10))

purpose_risk.sort_values(ascending=False).plot(
    kind="bar",
    color="steelblue",
    edgecolor="black",
    width=0.7,
    ax=axes[0, 0]
)

axes[0, 0].axhline(
    y=non_repayment_rate,
    color="red",
    linestyle="--",
    label="Overall Non-Repayment Rate"
)

axes[0, 0].legend()
axes[0, 0].set_title("Non-Repayment Rate by Loan Purpose")
axes[0, 0].set_xlabel("Loan Purpose")
axes[0, 0].set_ylabel("Non-Repayment Rate (%)")
axes[0, 0].tick_params(axis="x", rotation=30)
axes[0, 0].grid(axis="y", alpha=0.3)

        ##ficorisk graph

fico_risk.plot(
    kind="bar",
    color="seagreen",
    edgecolor="black",
    width=1,
    ax=axes[0, 1]
)
axes[0, 0].axhline(
    y=non_repayment_rate,
    color="red",
    linestyle="--",
    label="Overall Non-Repayment Rate"
)
axes[0, 1].legend()
axes[0, 1].set_title("Non-Repayment Rate by FICO Rating")
axes[0, 1].set_xlabel("FICO Rating")
axes[0, 1].set_ylabel("Non-Repayment Rate (%)")
axes[0, 1].tick_params(axis="x", rotation=30)
axes[0, 1].grid(axis="y", alpha=0.3)

    ##int graph

interest_risk.plot(
    kind="line",
    color="darkorange",
    marker="o",
    linewidth=3,
    markersize=8,
    ax=axes[1, 0]
)
axes[0, 0].axhline(
    y= non_repayment_rate,
    color = "Red",
    linestyle= "--",
    label = "Overall Non-Repayment Rate"

)

axes[1,0].legend()
axes[1,0].set_title("Non-Repayment Rate by Interest Rate")
axes[1,0].set_xlabel("Interest Rate (%)")
axes[1,0].set_ylabel("Non-Repayment Rate (%)")
axes[1,0].tick_params(axis="x", rotation=30)
axes[1,0].grid(axis="y", alpha=0.3)




    ##dti graph

dti_risk.plot(
    kind="line",
    color="darkgreen",
    marker="o",
    linewidth=3,
    markersize=8,
    ax=axes[1, 1]
)
axes[1, 1].axhline(
    y= non_repayment_rate,
    color = "Red",
    linestyle= "--",
    label = "Overall Non-Repayment Rate"

)

axes[1,1].legend()
axes[1,1].set_title("Non-Repayment Rate by DTI")
axes[1,1].set_xlabel("Debt-To-Income Ratio")
axes[1,1].set_ylabel("Non-Repayment Rate (%)")
axes[1,1].tick_params(axis="x", rotation=30)
axes[1,1].grid(axis="y", alpha=0.3)

plt.tight_layout()
plt.show() 


