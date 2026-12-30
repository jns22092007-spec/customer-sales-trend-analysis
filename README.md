# customer-sales-trend-analysis
customer sales trend analysis dashboard
# Customer Sales Trend Analysis

An interactive Python and Streamlit dashboard for exploring sales revenue,
orders, products, customer activity, regions, and channels. It includes
transparent CSV cleaning, filters, charts, calculated insights, and downloads.

> **Sample data:** `data/customer_sales.csv` contains synthetic demonstration
> records only. Results from that file are not actual business or customer
> findings. Upload an authorized CSV to analyze your own data.

## Features

- Eight data-driven KPI cards: revenue, distinct orders, customers, average
  order value, quantity sold, highest-revenue product, best-performing region,
  and latest available month-over-month growth.
- Sidebar section navigation and filters for date range, product, region,
  sales channel, and customer name or ID search.
- Overview, product, customer, regional/channel, and data/export sections.
- Monthly revenue and order trends, product comparisons, top customers,
  repeat-customer summaries, and interactive regional/channel charts.
- Cleaning summary with counts for exact duplicate rows, invalid rows, accepted
  rows, and revenue values recalculated due to disagreement.
- Relative RFM segments when at least three customers are available.
- Clearly labeled next-month estimate when at least six calendar months are
  available. The estimate is the mean revenue of the last three calendar months.
- Download buttons for filtered records and aggregate analysis results.
- Focused unit tests for the analytical functions.

## Technologies

- Python 3.10 or later
- Pandas and NumPy
- Matplotlib and Plotly
- Streamlit
- CSV input and downloads

## Project structure

```text
app.py                         Streamlit dashboard
analysis.py                    Analysis helpers and aggregate export
modules/data_cleaning.py       CSV validation, cleaning, cleaning report
modules/sales_analysis.py      KPIs, monthly trends, grouped sales, estimate
modules/customer_analysis.py   Customer summary, repeat status, relative RFM
modules/visualizations.py      Plotly and Matplotlib chart builders
data/customer_sales.csv        Synthetic demonstration data
tests/test_analysis.py         Focused unit tests
PROJECT_REPORT.md              Academic report in Markdown
requirements.txt               Application dependencies
```

## Installation on Windows

Open the project folder in VS Code, then open **Terminal → New Terminal**. Make
sure the current directory is the project root (the folder containing `app.py`
and `requirements.txt`). In PowerShell, run:

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Python 3.10 or newer is required. If PowerShell blocks virtual environment
activation, either allow activation according to your computer's policy or use
the environment's executable directly:

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The application dependencies are listed in `requirements.txt`. The Word report
is already generated; `python-docx` is not required to run the dashboard.

## Run the dashboard

Run from the project root:

```powershell
python -m streamlit run app.py
```

Streamlit prints a local URL (normally `http://localhost:8501`) in the
terminal. Open that URL in a browser. Keep the terminal running while using the
dashboard; press **Ctrl+C** there to stop the local server.

The included synthetic CSV loads by default. To analyze another file, choose
**Upload a sales CSV** in the sidebar. Select a dashboard section, adjust
filters as needed, and use **Reset filters** to clear selections. The **Data &
exports** section contains the filtered-record and analysis-result downloads.

## GitHub setup

The project folder is not currently a Git repository. First create an empty
repository on GitHub (choose public or private; do not initialize it with a
README, license, or `.gitignore`). Then open a terminal in this project root,
review the files that will be committed, and run:

```powershell
git init -b main
git add .gitignore requirements.txt app.py analysis.py modules data tests README.md PROJECT_REPORT.md
git status --short
git diff --cached --check
git commit -m "Prepare sales analysis dashboard for deployment"
git remote add origin https://github.com/YOUR_USERNAME/REPOSITORY.git
git push -u origin main
```

Replace `YOUR_USERNAME` and `REPOSITORY` with the GitHub account or
organization and repository name you created. Review `git status` before
committing; do not stage local virtual environments, cache files, `.env` files,
or Streamlit secrets. Authenticate using GitHub's browser sign-in or the
credential manager. Never paste a password or access token into source files,
the remote URL, or chat.

The current bundled CSV is synthetic and is included for the dashboard's
default demo. Do not commit private customer data. If replacing the sample,
confirm you have permission to publish the data in the selected repository and
deployed app.

## Deploy on Streamlit Community Cloud

The entry point is **`app.py` in the repository root**. Community Cloud runs
the app from the repository root, where `requirements.txt`, `modules/`, and
`data/customer_sales.csv` are available.

1. Push the project to GitHub using the steps above.
2. Sign in at [share.streamlit.io](https://share.streamlit.io/) with the GitHub
   account that can access the repository.
3. Choose **Create app**, then select the repository, the `main` branch, and
   `app.py` as the main file path.
4. In **Advanced settings**, choose Python 3.13 if it is available. The app was
   checked locally with Python 3.13; the source supports Python 3.10 or later.
   Community Cloud's default Python version can change, so keep the deployment
   runtime and local test runtime aligned.
5. Deploy and check the build and app logs for errors. The app URL is provided
   in the Community Cloud workspace. Subsequent GitHub commits to the deployed
   branch are used to update the app.

This dashboard does not require API keys or secrets. Do not create or upload a
secrets file for this application. If a future feature needs credentials, keep
local values in the ignored `.streamlit/secrets.toml` and configure deployed
values through Community Cloud's **Advanced settings → Secrets**; never commit
them to GitHub.

Before sharing the deployed URL, remember that the CSV uploader lets viewers
analyze data in their app session. Only deploy or upload data you are authorized
to share. Community Cloud installs dependencies from the root
`requirements.txt`; no extra operating-system packages are used by this
project.

Official deployment guidance:

- [Deploy an app on Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)
- [File organization](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/file-organization)
- [App dependencies](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies)
- [Secrets management](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management)

## Dataset format

The CSV needs a header row and these required columns:

| Column | Requirement and meaning |
| --- | --- |
| `order_id` | Required order identifier; repeated IDs may represent multiple order lines. |
| `order_date` | Required date parseable by Pandas. |
| `customer_id` | Required stable customer identifier. |
| `product` | Required product name or identifier. |
| `quantity` | Required positive numeric quantity. |
| `unit_price` | Required non-negative numeric price per unit. |
| `region` | Required region. |
| `sales_channel` | Required channel, such as Online or Retail. |
| `customer_name` | Optional display name; missing/blank names use the customer ID. |
| `revenue` | Optional; checked against quantity × unit price and recalculated. |

Column names are trimmed, lowercased, and spaces become underscores. The
application analyzes a cleaned in-memory copy and does not overwrite the
original CSV. Exact duplicate rows and records with missing required values,
unparseable dates, non-positive quantities, or invalid/negative prices are
excluded and counted in the dashboard. Revenue is calculated as
`quantity × unit_price`; disagreements in supplied revenue are counted and
replaced.

Revenue is displayed in the input data's units. The application does not infer
a currency, perform currency conversion, or account for taxes, discounts,
refunds, or profit.

## Run the tests

With the virtual environment active, from the project root:

```powershell
python -m unittest discover -s tests -v
```

The tests cover data cleaning and its report, missing required fields, KPI and
monthly calculations, month-over-month growth with zero previous revenue,
analysis export, forecast availability, and the RFM minimum-customer condition.

## Screenshots

No screenshots are bundled. Add captures from the running application here
before a presentation or submission, for example:

```text
screenshots/dashboard-overview.png
screenshots/product-customer-analysis.png
screenshots/region-channel-analysis.png
```

## Troubleshooting

- **`python` is not recognized:** install Python 3.10+ and enable the Python
  launcher/path option, or use the interpreter configured in VS Code.
- **`ModuleNotFoundError`:** activate `.venv` and run
  `python -m pip install -r requirements.txt` again.
- **Streamlit command is unavailable:** run `python -m streamlit run app.py`
  from the project root.
- **Missing required columns:** check the schema table and ensure the CSV
  contains a header row.
- **No valid sales rows remain:** check required values, dates, positive
  quantities, and non-negative numeric prices. The dashboard shows cleaning
  counts when valid data remains.
- **No forecast shown:** at least six calendar months must be represented in
  the currently filtered data.
- **No RFM table shown:** at least three distinct customers must be present in
  the currently filtered data.
- **No rows match filters:** clear the filters or press **Reset filters**.
- **Port 8501 is busy:** stop the other Streamlit process or specify another
  port, for example `python -m streamlit run app.py --server.port 8502`.

## Report

`PROJECT_REPORT.md` contains the complete academic report in editable
Markdown. Replace bracketed student, institution, guide, and submission
fields, confirm the institution's required certificate/declaration wording,
and insert actual dashboard screenshots before submitting.

## Scope and limitations

The project provides descriptive summaries, not causal analysis. Repeat status
and RFM labels are calculated from the currently selected records. Monthly
growth can be affected by partial-month date filters. The trailing-three-month
estimate is a simple baseline without a confidence interval or seasonality
model.
