from collections import defaultdict
import numpy as np
from sklearn.linear_model import LinearRegression

def forecast_monthly_expense(transactions):
    # transactions is an iterable of (date, amount) expense records.
    totals = defaultdict(float)
    for tx_date, amount in transactions:
        totals[tx_date.strftime("%Y-%m")] += float(amount)
    months = sorted(totals)
    if len(months) < 3:
        return {"value": None, "message": "Add expenses in at least 3 different months to create a forecast."}
    y = np.array([totals[m] for m in months], dtype=float)
    x = np.arange(len(y)).reshape(-1, 1)
    model = LinearRegression().fit(x, y)
    forecast = max(0.0, float(model.predict([[len(y)]])[0]))
    return {"value": round(forecast, 2), "message": "Estimated total expense for the next month based on your monthly history."}
