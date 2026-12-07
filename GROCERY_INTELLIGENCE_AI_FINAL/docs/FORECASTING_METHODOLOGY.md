# Forecasting methodology

The model aggregates sales to a daily product panel and creates calendar, lag and rolling-window features. A Random Forest regressor is trained on earlier dates and evaluated on a chronological holdout covering the latest 28 days. MAE, RMSE and MAPE are reported. Future values are generated recursively, feeding each prediction into subsequent lag features.

This is an educational baseline on synthetic data. It should be benchmarked against seasonal-naive and moving-average methods, backtested over multiple rolling windows, and calibrated on real store data before operational use.
