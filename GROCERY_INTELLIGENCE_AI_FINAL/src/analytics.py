import numpy as np
import pandas as pd

def kpis(p,s):
    today=pd.Timestamp.today().normalize()
    near=p.expiry_date.between(today,today+pd.Timedelta(days=30)).sum()
    revenue=float(s.revenue.sum()); profit=float(s.gross_profit.sum())
    return {"products":int(p.product_id.nunique()),"revenue":revenue,"profit":profit,
            "inventory_value":float((p.stock_qty*p.unit_cost).sum()),
            "units":int(s.units_sold.sum()),
            "low":int(((p.stock_qty>0)&(p.stock_qty<=p.reorder_level)).sum()),
            "out":int((p.stock_qty<=0).sum()),"near_expiry":int(near),
            "margin":profit/revenue*100 if revenue else 0}

def inventory_view(p):
    d=p.copy(); today=pd.Timestamp.today().normalize()
    d["days_to_expiry"]=(d.expiry_date-today).dt.days
    d["stock_status"]=np.select([d.stock_qty<=0,d.stock_qty<=d.reorder_level],["Out of stock","Low stock"],default="Healthy")
    d["expiry_status"]=np.select([d.days_to_expiry<0,d.days_to_expiry<=30],["Expired","Near expiry"],default="OK")
    d["inventory_value"]=d.stock_qty*d.unit_cost
    return d

def reorder_view(p,s,lead_days=4,safety_days=2):
    demand=s.groupby("product_id").units_sold.mean().rename("avg_daily_demand")
    d=p.merge(demand,on="product_id",how="left")
    d["avg_daily_demand"]=d.avg_daily_demand.fillna(0)
    d["safety_stock"]=np.ceil(d.avg_daily_demand*safety_days)
    d["reorder_point"]=np.ceil(d.avg_daily_demand*lead_days+d.safety_stock)
    d["recommended_qty"]=(d.reorder_point*2-d.stock_qty).clip(lower=0).astype(int)
    d["action"]=np.where(d.stock_qty<=d.reorder_point,"Review reorder","Monitor")
    return d.sort_values("recommended_qty",ascending=False)

def daily_sales(s):
    return s.groupby("date",as_index=False).agg(revenue=("revenue","sum"),profit=("gross_profit","sum"),units=("units_sold","sum")).sort_values("date")

def abc_analysis(s):
    d=s.groupby("product_name",as_index=False).revenue.sum().sort_values("revenue",ascending=False)
    d["revenue_share"]=d.revenue/d.revenue.sum()
    d["cumulative_share"]=d.revenue_share.cumsum()
    d["abc_class"]=np.select([d.cumulative_share<=.8,d.cumulative_share<=.95],["A","B"],default="C")
    return d
