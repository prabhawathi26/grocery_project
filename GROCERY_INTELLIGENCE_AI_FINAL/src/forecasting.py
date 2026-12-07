import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

FEATURES=["product_code","dow","month","lag_1","lag_7","lag_14","rolling_7","rolling_28"]

def _features(frame, product_codes):
    rows=[]
    for pid,g in frame.groupby("product_id"):
        g=g.set_index("date").sort_index()
        full=pd.date_range(g.index.min(),g.index.max(),freq="D")
        y=g["units_sold"].reindex(full,fill_value=0).astype(float)
        code=product_codes[pid]
        for i in range(28,len(y)):
            dt=y.index[i]
            rows.append({"date":dt,"product_id":pid,"product_code":code,"dow":dt.dayofweek,"month":dt.month,
                         "lag_1":y.iloc[i-1],"lag_7":y.iloc[i-7],"lag_14":y.iloc[i-14],
                         "rolling_7":y.iloc[i-7:i].mean(),"rolling_28":y.iloc[i-28:i].mean(),"target":y.iloc[i]})
    return pd.DataFrame(rows)

def train_and_evaluate(sales):
    daily=sales.groupby(["product_id","date"],as_index=False).units_sold.sum()
    product_codes={pid:i for i,pid in enumerate(sorted(daily.product_id.unique()))}
    data=_features(daily,product_codes)
    if len(data)<100:
        return None, {"status":"Insufficient history for model training."}
    cutoff=data.date.max()-pd.Timedelta(days=28)
    train=data[data.date<=cutoff]; test=data[data.date>cutoff]
    if len(train)<50 or len(test)<10:
        return None, {"status":"Insufficient chronological holdout observations."}
    model=RandomForestRegressor(n_estimators=120,max_depth=12,min_samples_leaf=2,random_state=42,n_jobs=-1)
    model.fit(train[FEATURES],train.target)
    pred=np.maximum(0,model.predict(test[FEATURES]))
    rmse=float(np.sqrt(mean_squared_error(test.target,pred)))
    mae=float(mean_absolute_error(test.target,pred))
    denom=np.maximum(test.target.to_numpy(),1)
    mape=float(np.mean(np.abs(test.target.to_numpy()-pred)/denom)*100)
    return (model,product_codes,daily), {"status":"Evaluated","mae":mae,"rmse":rmse,"mape":mape,"train_rows":len(train),"test_rows":len(test),"holdout_start":str(test.date.min().date())}

def forecast_one(sales,product_name,horizon=14):
    trained,metrics=train_and_evaluate(sales)
    if trained is None: return pd.DataFrame(),metrics
    model,codes,daily=trained
    matches=sales.loc[sales.product_name==product_name,"product_id"].unique()
    if len(matches)==0: return pd.DataFrame(),metrics
    pid=matches[0]
    hist=daily[daily.product_id==pid].set_index("date").units_sold.sort_index()
    full=pd.date_range(hist.index.min(),hist.index.max(),freq="D")
    hist=hist.reindex(full,fill_value=0).astype(float)
    if len(hist)<28: return pd.DataFrame(),metrics
    vals=list(hist.values); dates=[]
    for _ in range(horizon):
        dt=hist.index.max()+pd.Timedelta(days=len(dates)+1)
        arr=np.array(vals,dtype=float)
        x=pd.DataFrame([{"product_code":codes[pid],"dow":dt.dayofweek,"month":dt.month,
                         "lag_1":arr[-1],"lag_7":arr[-7],"lag_14":arr[-14],
                         "rolling_7":arr[-7:].mean(),"rolling_28":arr[-28:].mean()}])
        pred=max(0.0,float(model.predict(x[FEATURES])[0]))
        vals.append(pred); dates.append(dt)
    return pd.DataFrame({"date":dates,"forecast_units":np.round(vals[-horizon:],1)}),metrics
