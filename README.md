# SmartBiz AI

SmartBiz AI is a retail sales analytics project that combines data cleaning,
business intelligence, revenue prediction, and a Flask dashboard. It is built
around the UCI Online Retail II dataset.

## Features

- Interactive sales dashboard with revenue, customer, and transaction KPIs.
- Monthly revenue and business-advisor insights backed by MySQL data.
- Revenue prediction using a saved machine-learning model.
- CSV and Excel upload, data cleaning, analysis, and dashboard building.
- CSV export and a downloadable Power BI dashboard.
- Data exploration, cleaning, and model-training scripts in `notebooks/`.

## Technology

- Python, Flask, Pandas, NumPy, scikit-learn
- MySQL and `mysql-connector-python`
- HTML, CSS, and JavaScript
- Power BI

## Project layout

```text
website/
  app.py                 Flask application and API routes
  db_config.py           Local MySQL connection settings (not committed)
  advisor/               Business-insight generation
  static/                CSS, JavaScript, and favicon
  templates/             Dashboard page
notebooks/                Data preparation and machine-learning scripts
data/
  raw/                    Source dataset location (download separately)
  processed/              Cleaned and prepared data
  reports/                Analysis reports and charts
models/                   Saved prediction model
powerbi/                  Power BI dashboard
sql/                      Business-analysis queries
docs/                     Data dictionary
```

## Requirements

- Python 3
- MySQL Server
- The UCI Online Retail II Excel dataset for running the data-preparation scripts

## Setup

Run these commands from the repository root in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell prevents environment activation, run the virtual environment's
Python directly instead, for example:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Configure MySQL

The dashboard's sales endpoints expect a MySQL database named `smartbiz_ai`
with an `online_retail` table containing the cleaned sales data. Create the
database and table before starting the app. The import script expects the table
to already exist.

Create `website/db_config.py` locally with your own connection details (this
file is ignored by Git):

```python
DB_CONFIG = {
    "host": "localhost",
    "user": "your_mysql_user",
    "password": "your_mysql_password",
    "database": "smartbiz_ai",
}
```

Do not commit real database credentials.

### Prepare the dataset (optional)

Download the Online Retail II workbook from the
[UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/502/online+retail+ii)
and place it at `data/raw/online_retail_II.xlsx`. The data and processed
outputs are excluded from Git. Run the scripts from the repository root:

```powershell
python .\notebooks\02_data_cleaning_eda.py
```

The cleaning script writes `data/processed/cleaned_online_retail.csv`. To load
that data into MySQL, first create the required database and table, then run:

```powershell
python .\notebooks\06_import_csv_to_mysql.py
```

The import script prompts for the MySQL password and stops if the table already
contains records, to help avoid duplicate imports.

## Run the dashboard

With dependencies installed and MySQL configured:

```powershell
python .\website\app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). The health endpoint is
available at `/health`.

## Main API routes

| Route | Purpose |
|---|---|
| `/health` | Check that the Flask backend is running |
| `/api/kpis` | Retrieve revenue, customer, and transaction KPIs |
| `/api/monthly-revenue` | Retrieve monthly revenue |
| `/api/business-advisor` | Generate business insights |
| `/api/prediction` | Get a revenue prediction |
| `/api/export/csv` | Export sales data as CSV |
| `/api/upload-data` | Upload a CSV or Excel file for cleaning |
| `/api/analyze-upload` | Analyze uploaded data |
| `/api/build-dashboard` | Build a dashboard from uploaded data |
| `/downloads/powerbi` | Download the Power BI report |

## Documentation

- [Data dictionary](docs/data_dictionary.md)
- SQL business-analysis queries: `sql/day3_business_analysis.sql`

## Dataset notes

Revenue is calculated as quantity multiplied by unit price. Negative quantities
may represent returns. Product cost is not included, so the dataset does not
support profit calculations. Missing customer IDs can limit customer-level
analysis.

## Author

Karan Ambhore
