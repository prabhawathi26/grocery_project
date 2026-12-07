# Operations guide

1. Install a compatible Python version and create a virtual environment.
2. Install packages with `pip install -r requirements.txt`.
3. Run `python -m streamlit run app.py`.
4. The first run creates `database/grocery_intelligence.db` and seeds it from CSV data.
5. Stock movements and new products are saved in SQLite.
6. Use the sidebar reset button only when you intend to delete local database changes and reseed the sample data.
7. Run tests with `python -m pytest -q`.

The forecasting page trains a model when requested. On modest hardware this may take a few seconds.
