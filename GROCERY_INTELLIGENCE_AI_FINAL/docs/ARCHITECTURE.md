# Architecture

- **Presentation:** Streamlit application in `app.py`.
- **Data ingestion:** CSV schema validation in `src/data.py`.
- **Persistence:** SQLite schema, seed process and CRUD-like operations in `src/database.py`.
- **Analytics:** KPI, inventory, ABC and replenishment logic in `src/analytics.py`.
- **Forecasting:** lag-feature Random Forest training, chronological holdout and recursive forecasts in `src/forecasting.py`.
- **Exports:** Excel workbook generation in `src/exporting.py`.
- **Data:** Synthetic CSV source files in `data/sample/`.

The application is a local portfolio build. Production use needs authentication, role-based access, backups, audit logs, deployment hardening and review with real operational data.
