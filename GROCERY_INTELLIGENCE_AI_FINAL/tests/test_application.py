import pandas as pd
from src.analytics import inventory_view, reorder_view, abc_analysis
from src.database import initialize_database, read_products, read_sales, update_stock, connect
from src.forecasting import forecast_one

def test_seeded_database_has_data(tmp_path, monkeypatch):
    # Use normal project database initialization; validate bundled data seed.
    initialize_database(reset=True)
    assert len(read_products()) >= 20
    assert len(read_sales()) > 1000

def test_inventory_classification():
    p=pd.DataFrame({"product_id":["x","y"],"product_name":["X","Y"],"stock_qty":[0,2],"reorder_level":[1,5],"unit_cost":[1,1],"expiry_date":pd.to_datetime(["2030-01-01","2030-01-01"])})
    d=inventory_view(p)
    assert set(d.stock_status)=={"Out of stock","Low stock"}

def test_reorder_recommendations_nonnegative():
    p=pd.DataFrame({"product_id":["x"],"product_name":["X"],"stock_qty":[1],"reorder_level":[2],"unit_cost":[1],"unit_price":[2],"category":["C"],"supplier":["S"],"expiry_date":pd.to_datetime(["2030-01-01"])})
    s=pd.DataFrame({"product_id":["x"]*10,"units_sold":[5]*10})
    r=reorder_view(p,s)
    assert int(r.iloc[0].recommended_qty)>=0

def test_abc_analysis():
    s=pd.DataFrame({"product_name":["A","B","C"],"revenue":[80,15,5]})
    assert abc_analysis(s).iloc[0].abc_class=="A"

def test_forecast_nonnegative_and_horizon():
    dates=pd.date_range("2025-01-01",periods=70)
    rows=[]
    for pid,name in [("x","X"),("y","Y"),("z","Z"),("w","W")]:
        for dt in dates:
            rows.append({"product_id":pid,"product_name":name,"date":dt,"units_sold":5+(dt.dayofweek==5)*2})
    s=pd.DataFrame(rows)
    fc,metrics=forecast_one(s,"X",7)
    assert len(fc)==7
    assert (fc.forecast_units>=0).all()
