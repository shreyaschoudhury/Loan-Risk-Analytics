# Loan Risk Analytics Dashboard

An interactive financial analytics dashboard built using Python,
SQL, Pandas, Matplotlib, and Streamlit to investigate factors
associated with loan non-repayment.

## Project Overview

This project analyzes 9,578 historical LendingClub loan records
to identify relationships between borrower characteristics,
loan conditions, and repayment outcomes.

## Dashboard preview

![LoanRisk dashboard with filters, summary metrics and charts](dashboard.png)

## Technologies Used

- Python
- SQLite
- Pandas
- Matplotlib
- Streamlit

## Features

- Interactive financial dashboard
- Dynamic loan purpose and credit rating filters
- Adjustable interest rate and debt-to-income sliders
- Automated risk analysis
- SQL-based data storage and aggregation
- Interactive data tables and CSV exports
- Four dynamic financial visualizations

## Key Findings

- Overall non-repayment rate was 16.01%.
- Small business loans had the highest non-repayment
  rate at 27.79%.
- Major purchase loans had the lowest non-repayment
  rate at 11.21%.
- Borrowers with Fair credit ratings experienced a
  non-repayment rate of 25.80%, compared with 6.90%
  for Exceptional credit ratings.

## Limitations

The analysis identifies historical correlations and does
not establish causation or predict individual borrower outcomes.
Some borrower categories contain relatively small sample sizes.

## Dataset

[LendingClub Historical Loan Dataset](https://github.com/tdanimals/Lending-Club-Project/blob/main/loan_data.csv)

## Run locally

Tested with Python 3.13. From the project folder, create an environment and install the dependencies.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Download the [source CSV](https://raw.githubusercontent.com/tdanimals/Lending-Club-Project/main/loan_data.csv) and save it as `lending_club.csv` in this folder. The source data and generated SQLite database are excluded from Git.

```bash
python3 analysis.py
python3 -m streamlit run dashboard.py
```

The first command groups the loans by credit score, interest rate and debt-to-income ratio, then writes the results to the `lending_club` table in `loans.db`. Close the chart window to return to the terminal. The second command starts the interactive dashboard.

## Check the results

With all filters at their defaults, expect 9,578 loans and a 16.01% non-repayment rate. Select interest rates from 8% to 12% and debt-to-income ratios from 0% to 10%. The dashboard should show 1,643 loans and a non-repayment rate of 11.99%.

## Author

Shreyas Choudhury
