import numpy as np
from sklearn.ensemble import IsolationForest

def detect_anomalies(transactions):
    # transactions: iterable of Transaction objects
    items = list(transactions)
    if len(items) < 5:
        return []
    values = np.array([t.amount for t in items], dtype=float).reshape(-1, 1)
    labels = IsolationForest(contamination=0.15, random_state=42).fit_predict(values)
    return [t for t, label in zip(items, labels) if label == -1]
