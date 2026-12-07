import sqlite3
import pandas as pd
from .config import DB_PATH
from .data import load_csv_data

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.execute("PRAGMA foreign_keys=ON")
    return con

def initialize_database(reset=False):
    if reset and DB_PATH.exists():
        DB_PATH.unlink()
    con=connect()
    con.executescript("""
    CREATE TABLE IF NOT EXISTS products (
      product_id TEXT PRIMARY KEY, product_name TEXT NOT NULL, category TEXT NOT NULL,
      supplier TEXT, unit_cost REAL NOT NULL CHECK(unit_cost>=0),
      unit_price REAL NOT NULL CHECK(unit_price>=0), stock_qty INTEGER NOT NULL CHECK(stock_qty>=0),
      reorder_level INTEGER NOT NULL CHECK(reorder_level>=0), expiry_date TEXT,
      shelf_life_days INTEGER, status TEXT DEFAULT 'Active'
    );
    CREATE TABLE IF NOT EXISTS sales (
      sale_id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT NOT NULL,
      product_id TEXT NOT NULL, product_name TEXT NOT NULL, category TEXT NOT NULL,
      units_sold INTEGER NOT NULL CHECK(units_sold>=0), revenue REAL NOT NULL,
      cost REAL NOT NULL, gross_profit REAL NOT NULL
    );
    CREATE TABLE IF NOT EXISTS stock_movements (
      movement_id INTEGER PRIMARY KEY AUTOINCREMENT, product_id TEXT NOT NULL,
      movement_type TEXT NOT NULL, quantity INTEGER NOT NULL, note TEXT,
      created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """)
    count=con.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    if count==0:
        p,s=load_csv_data()
        p=p.copy(); p["expiry_date"]=p["expiry_date"].dt.strftime("%Y-%m-%d")
        p.to_sql("products",con,if_exists="append",index=False)
        s=s.copy(); s["date"]=s["date"].dt.strftime("%Y-%m-%d")
        s.to_sql("sales",con,if_exists="append",index=False)
    con.commit(); con.close()

def read_products():
    with connect() as con:
        return pd.read_sql_query("SELECT * FROM products ORDER BY product_name",con,parse_dates=["expiry_date"])

def read_sales():
    with connect() as con:
        return pd.read_sql_query("SELECT * FROM sales ORDER BY date",con,parse_dates=["date"])

def update_stock(product_id, quantity, movement_type, note=""):
    if quantity <= 0: raise ValueError("Quantity must be greater than zero.")
    if movement_type not in {"IN","OUT"}: raise ValueError("Movement must be IN or OUT.")
    with connect() as con:
        row=con.execute("SELECT stock_qty FROM products WHERE product_id=?",(product_id,)).fetchone()
        if row is None: raise ValueError("Product not found.")
        new_qty=row[0]+quantity if movement_type=="IN" else row[0]-quantity
        if new_qty < 0: raise ValueError("Insufficient stock for this stock-out movement.")
        con.execute("UPDATE products SET stock_qty=? WHERE product_id=?",(new_qty,product_id))
        con.execute("INSERT INTO stock_movements(product_id,movement_type,quantity,note) VALUES(?,?,?,?)",(product_id,movement_type,quantity,note))
        con.commit()

def add_product(values):
    with connect() as con:
        con.execute("""INSERT INTO products(product_id,product_name,category,supplier,unit_cost,unit_price,stock_qty,reorder_level,expiry_date,shelf_life_days,status)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",tuple(values))
        con.commit()

def get_movements():
    with connect() as con:
        return pd.read_sql_query("SELECT * FROM stock_movements ORDER BY created_at DESC LIMIT 300",con)
