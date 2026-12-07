import pandas as pd
from .config import DATA_DIR

def load_csv_data():
    products = pd.read_csv(DATA_DIR / "products.csv", parse_dates=["expiry_date"])
    sales = pd.read_csv(DATA_DIR / "sales.csv", parse_dates=["date"])
    required_p = {"product_id","product_name","category","unit_cost","unit_price","stock_qty","reorder_level","expiry_date"}
    required_s = {"date","product_id","product_name","category","units_sold","revenue","cost","gross_profit"}
    if not required_p.issubset(products.columns):
        raise ValueError(f"Products CSV missing columns: {sorted(required_p-set(products.columns))}")
    if not required_s.issubset(sales.columns):
        raise ValueError(f"Sales CSV missing columns: {sorted(required_s-set(sales.columns))}")
    if products["product_id"].duplicated().any():
        raise ValueError("Duplicate product_id values found.")
    if (sales[["units_sold","revenue","cost"]] < 0).any().any():
        raise ValueError("Negative sales values found.")
    return products, sales
