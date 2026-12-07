import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from src.database import initialize_database,read_products,read_sales,update_stock,add_product,get_movements
from src.analytics import kpis,inventory_view,reorder_view,daily_sales,abc_analysis
from src.forecasting import forecast_one
from src.exporting import dataframe_xlsx

st.set_page_config(page_title="Grocery Intelligence | Retail Operations",page_icon="🛒",layout="wide",initial_sidebar_state="expanded")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.stApp{background:linear-gradient(135deg,#f4f7fb 0%,#f8fafc 46%,#edf4f5 100%)}
.block-container{max-width:1480px;padding-top:1.2rem;padding-bottom:2rem}
.brandbar{display:flex;align-items:center;gap:12px;padding:10px 0 18px}
.brandmark{width:44px;height:44px;border-radius:14px;background:linear-gradient(145deg,#173a63,#0c9b91);display:flex;align-items:center;justify-content:center;color:white;font-size:22px;box-shadow:0 8px 20px #12385a30}
.brandtitle{font-family:Manrope;font-size:1.08rem;font-weight:800;color:#102b49;letter-spacing:-.4px}
.brandmeta{font-size:.68rem;color:#71839a;letter-spacing:1.4px;font-weight:700}
.hero{background:linear-gradient(112deg,#10243d,#17466b 58%,#087e79);border-radius:22px;padding:28px 32px;color:white;box-shadow:0 16px 38px rgba(16,42,71,.15);position:relative;overflow:hidden;animation:enter .55s ease-out both}
.hero:after{content:"";position:absolute;width:280px;height:280px;right:-70px;top:-150px;border:1px solid #ffffff30;border-radius:50%;box-shadow:0 0 0 28px #ffffff0b,0 0 0 58px #ffffff08;animation:orbit 14s linear infinite}
.hero h1{font-family:Manrope;font-size:2.1rem;font-weight:800;letter-spacing:-1.2px;margin:0}
.hero p{margin:7px 0 0;color:#c6dbea}
.eyebrow{font-size:.68rem;letter-spacing:1.7px;text-transform:uppercase;color:#8fd7d1;font-weight:800}
div[data-testid="stMetric"]{background:#ffffffd9;border:1px solid #e1e8f0;padding:13px 15px;border-radius:15px;box-shadow:0 5px 16px #1b38540a;transition:transform .18s ease,box-shadow .18s ease}
div[data-testid="stMetric"]:hover{transform:translateY(-3px);box-shadow:0 12px 24px #1b385416}
div[data-testid="stDataFrame"]{border:1px solid #e0e8f0;border-radius:14px;overflow:hidden}
.stTabs [data-baseweb="tab"]{font-weight:700}
section[data-testid="stSidebar"]{background:#f0f4f8}
@keyframes enter{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}
@keyframes orbit{to{transform:rotate(360deg)}}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation:none!important;transition:none!important}}
</style>
<div class="brandbar"><div class="brandmark">G</div><div><div class="brandtitle">GROCERY INTELLIGENCE</div><div class="brandmeta">RETAIL OPERATIONS & ANALYTICS</div></div></div>
<div class="hero"><div class="eyebrow">Store performance workspace · Edition 3.0</div><h1>Clarity for every shelf.<br>Confidence in every decision.</h1><p>Inventory control, commercial performance and demand planning in one considered workspace.</p></div>
""",unsafe_allow_html=True)

initialize_database()
p=read_products(); s=read_sales()
m=kpis(p,s); inv=inventory_view(p); rec=reorder_view(p,s); trend=daily_sales(s)
with st.sidebar:
    st.markdown("### Workspace")
    page=st.radio("Navigate",["Executive overview","Inventory control","Sales performance","Forecast laboratory","Replenishment desk","Product administration","Data & exports"])
    st.divider()
    st.caption("DEMONSTRATION DATA")
    st.success(f"{len(p)} products · {len(s):,} sales rows")
    st.caption("All records are synthetic. Currency: INR.")
    if st.button("Reload sample database",use_container_width=True):
        initialize_database(reset=True); st.rerun()

if page=="Executive overview":
    st.subheader("Executive overview")
    cols=st.columns(4)
    for c,(label,val) in zip(cols,[("Net sales revenue",f"₹{m['revenue']:,.0f}"),("Gross profit",f"₹{m['profit']:,.0f}"),("Inventory at cost",f"₹{m['inventory_value']:,.0f}"),("Gross margin",f"{m['margin']:.1f}%")]): c.metric(label,val)
    cols=st.columns(4)
    for c,(label,val) in zip(cols,[("Product lines",m["products"]),("Units sold",f"{m['units']:,}"),("Low stock",m["low"]),("Expiry watch",m["near_expiry"])]): c.metric(label,val)
    a,b=st.columns([1.55,1])
    with a:
        st.markdown("#### Revenue through the year")
        st.plotly_chart(px.area(trend,x="date",y="revenue",template="plotly_white",color_discrete_sequence=["#2463a6"]),use_container_width=True)
    with b:
        st.markdown("#### Sales by category")
        cat=s.groupby("category",as_index=False).revenue.sum()
        st.plotly_chart(px.pie(cat,names="category",values="revenue",hole=.64,template="plotly_white"),use_container_width=True)
    st.markdown("#### 3D product performance map")
    agg=s.groupby(["product_id","product_name","category"],as_index=False).agg(revenue=("revenue","sum"),units=("units_sold","sum"))
    xyz=agg.merge(p[["product_id","stock_qty"]],on="product_id")
    xyz["category_code"]=xyz.category.astype("category").cat.codes
    fig=px.scatter_3d(xyz,x="category_code",y="stock_qty",z="revenue",color="category",size="units",hover_name="product_name",template="plotly_white",opacity=.82)
    fig.update_layout(height=500,margin=dict(l=0,r=0,t=20,b=0),scene=dict(xaxis_title="Category index",yaxis_title="Current stock",zaxis_title="Annual revenue (₹)"))
    st.plotly_chart(fig,use_container_width=True)
elif page=="Inventory control":
    st.subheader("Inventory control")
    a,b=st.columns(2)
    cat=a.selectbox("Category",["All"]+sorted(p.category.unique()))
    status=b.selectbox("Stock status",["All","Healthy","Low stock","Out of stock"])
    d=inv.copy()
    if cat!="All": d=d[d.category==cat]
    if status!="All": d=d[d.stock_status==status]
    st.dataframe(d,use_container_width=True,hide_index=True)
    st.download_button("Download inventory CSV",d.to_csv(index=False).encode(),"inventory.csv","text/csv")
    st.markdown("#### Expiry watchlist")
    st.dataframe(inv[inv.expiry_status!="OK"][["product_name","stock_qty","expiry_date","days_to_expiry","expiry_status"]],use_container_width=True,hide_index=True)
    st.markdown("#### Stock movement")
    with st.form("movement_form"):
        sku=st.selectbox("Product",p.product_id.tolist(),format_func=lambda x:p.loc[p.product_id==x,"product_name"].iloc[0])
        movement=st.radio("Movement",["IN","OUT"],horizontal=True)
        qty=st.number_input("Quantity",min_value=1,value=1,step=1)
        note=st.text_input("Reference / note")
        submitted=st.form_submit_button("Post stock movement")
        if submitted:
            try:
                update_stock(sku,int(qty),movement,note); st.success("Stock movement saved to SQLite."); st.rerun()
            except Exception as e: st.error(str(e))
    st.dataframe(get_movements(),use_container_width=True,hide_index=True)
elif page=="Sales performance":
    st.subheader("Sales performance")
    min_d=trend.date.min().date(); max_d=trend.date.max().date()
    date_range=st.date_input("Reporting period",(min_d,max_d))
    if isinstance(date_range,tuple) and len(date_range)==2:
        d=s[(s.date.dt.date>=date_range[0])&(s.date.dt.date<=date_range[1])]
    else: d=s
    a,b=st.columns(2)
    daily=daily_sales(d)
    with a: st.plotly_chart(px.line(daily,x="date",y="revenue",template="plotly_white",title="Daily revenue"),use_container_width=True)
    with b: st.plotly_chart(px.bar(d.groupby("category",as_index=False).gross_profit.sum(),x="category",y="gross_profit",template="plotly_white",title="Gross profit by category"),use_container_width=True)
    st.markdown("#### ABC product contribution")
    st.dataframe(abc_analysis(d),use_container_width=True,hide_index=True)
    st.download_button("Download filtered sales",d.to_csv(index=False).encode(),"sales_filtered.csv","text/csv")
elif page=="Forecast laboratory":
    st.subheader("Demand forecast laboratory")
    st.caption("A Random Forest model is trained on lag and calendar features, then evaluated on a chronological holdout. Results are exploratory and use synthetic data.")
    product=st.selectbox("Product to forecast",sorted(s.product_name.unique()))
    horizon=st.slider("Forecast horizon (days)",7,30,14)
    with st.spinner("Training and evaluating forecasting model..."):
        fc,metrics=forecast_one(s,product,horizon)
    if not fc.empty:
        a,b,c=st.columns(3)
        a.metric("Holdout MAE",f"{metrics['mae']:.2f}")
        b.metric("Holdout RMSE",f"{metrics['rmse']:.2f}")
        c.metric("Holdout MAPE",f"{metrics['mape']:.1f}%")
        hist=s[s.product_name==product].groupby("date",as_index=False).units_sold.sum().tail(60)
        fig=go.Figure()
        fig.add_trace(go.Scatter(x=hist.date,y=hist.units_sold,name="Observed demand",mode="lines",line=dict(color="#2463a6",width=2)))
        fig.add_trace(go.Scatter(x=fc.date,y=fc.forecast_units,name="Model forecast",mode="lines+markers",line=dict(color="#0d9488",dash="dash")))
        fig.update_layout(template="plotly_white",height=390,title="Observed demand and forward forecast")
        st.plotly_chart(fig,use_container_width=True)
        st.dataframe(fc,use_container_width=True,hide_index=True)
        st.caption(f"Chronological holdout begins {metrics['holdout_start']}; train rows: {metrics['train_rows']:,}, test rows: {metrics['test_rows']:,}.")
    else: st.warning(metrics.get("status","Not enough data."))
elif page=="Replenishment desk":
    st.subheader("Replenishment desk")
    a,b=st.columns(2)
    lead=a.slider("Supplier lead time (days)",1,21,4)
    safety=b.slider("Safety stock coverage (days)",0,14,2)
    r=reorder_view(p,s,lead,safety)
    st.caption("Recommendations are decision support estimates. Confirm supplier constraints and actual demand before ordering.")
    st.dataframe(r,use_container_width=True,hide_index=True)
    urgent=r[r.action=="Review reorder"]
    st.metric("Products requiring review",len(urgent))
    st.download_button("Download replenishment plan",urgent.to_csv(index=False).encode(),"replenishment_plan.csv","text/csv")
elif page=="Product administration":
    st.subheader("Product administration")
    st.dataframe(p,use_container_width=True,hide_index=True)
    st.markdown("#### Register a product")
    with st.form("add_product"):
        c1,c2=st.columns(2)
        pid=c1.text_input("SKU / Product ID")
        name=c2.text_input("Product name")
        cat=c1.text_input("Category")
        supplier=c2.text_input("Supplier")
        cost=c1.number_input("Unit cost (₹)",min_value=0.0,value=10.0)
        price=c2.number_input("Selling price (₹)",min_value=0.0,value=15.0)
        stock=c1.number_input("Opening stock",min_value=0,value=10,step=1)
        reorder=c2.number_input("Reorder level",min_value=0,value=5,step=1)
        expiry=c1.date_input("Expiry date",value=pd.Timestamp.today().date()+pd.Timedelta(days=90))
        shelf=c2.number_input("Shelf life (days)",min_value=1,value=90)
        ok=st.form_submit_button("Save product")
        if ok:
            try:
                if not pid.strip() or not name.strip() or not cat.strip(): raise ValueError("SKU, product name and category are required.")
                add_product([pid.strip(),name.strip(),cat.strip(),supplier.strip(),float(cost),float(price),int(stock),int(reorder),expiry.isoformat(),int(shelf),"Active"])
                st.success("Product saved in SQLite."); st.rerun()
            except Exception as e: st.error(str(e))
elif page=="Data & exports":
    st.subheader("Data governance and exports")
    checks=[("Product IDs are unique",p.product_id.is_unique),("No missing product values",not p.isna().any().any()),("Sales quantities are non-negative",(s.units_sold>=0).all()),("Sales dates are valid",pd.api.types.is_datetime64_any_dtype(s.date))]
    for label,passed in checks: st.write(("✓" if passed else "Review")+"  "+label)
    st.metric("Transaction rows",f"{len(s):,}")
    st.metric("Sales date coverage",f"{s.date.min().date()} to {s.date.max().date()}")
    xlsx=__import__("src.exporting",fromlist=["workbook_bytes"]).workbook_bytes({"Products":p,"Sales":s,"Reorder plan":rec})
    st.download_button("Download complete Excel workbook",xlsx,"grocery_intelligence_report.xlsx","application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    st.download_button("Download products CSV",p.to_csv(index=False).encode(),"products.csv","text/csv")
    st.download_button("Download sales CSV",s.to_csv(index=False).encode(),"sales.csv","text/csv")
st.divider()
st.caption("Grocery Intelligence · Edition 3.0 · Built for transparent retail decision support · Synthetic portfolio data")
