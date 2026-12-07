# Grocery Intelligence — Edition 3.0

A thoughtfully designed retail operations and analytics workspace for grocery businesses. The application brings inventory control, sales performance, demand forecasting and replenishment planning into one Streamlit interface.

## What is included
- Executive overview with revenue, profit, margin and inventory KPIs
- Interactive revenue and category charts plus a 3D product performance view
- Inventory health, expiry watchlist and stock movement posting
- SQLite persistence for product, sales and stock movement records
- Sales performance with date filters and ABC product contribution
- Random Forest demand forecast with chronological holdout evaluation
- Replenishment planning with adjustable lead time and safety-stock assumptions
- Product registration workflow
- Excel workbook and CSV exports
- Data quality checks and automated tests

## Data integrity
The included product and sales records are synthetic demonstration data. They are not real store records. Forecasting metrics are measured on a chronological holdout from the synthetic dataset; they do not establish performance on a real retailer's data. Reorder suggestions are decision-support estimates and should be reviewed before any purchase.

## Windows 11 installation
```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m streamlit run app.py
```
If PowerShell blocks activation, run this in the current terminal session only:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

## Tests
```powershell
python -m pytest -q
```

## Project layout
```text
GROCERY_INTELLIGENCE_AI_FINAL/
├── app.py
├── src/                 # data, database, analytics, forecasting, exports
├── data/sample/         # synthetic product and sales CSVs
├── database/            # SQLite database created on first run
├── reports/             # technical report
├── docs/                # architecture, data dictionary, operations
├── tests/               # automated tests
└── assets/              # local brand asset
```

## Forecasting method
A Random Forest regressor uses product identity, calendar fields, lagged demand and rolling demand features. Model evaluation reserves the most recent 28 dates as a chronological holdout. Future predictions are generated recursively. Review the MAE, RMSE and MAPE displayed in the Forecast Laboratory. MAPE can be unstable for low or zero actual demand; it is reported with a denominator floor of one unit.

## Database behavior
On first launch, SQLite is initialized and seeded from the bundled CSV data. Stock movements and newly registered products are stored in the local SQLite database. Use the sidebar's database reset action to recreate the sample database; this deletes local changes in that database.

## Limitations and production considerations
This is a portfolio demonstration, not a certified production system. It does not include user authentication, role-based authorization, supplier APIs, automated purchase-order execution, audit controls suitable for regulated environments, backup automation or cloud monitoring. Add these controls before real commercial deployment.

## License
MIT. See `LICENSE`.
