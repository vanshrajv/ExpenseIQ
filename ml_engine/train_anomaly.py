"""Demo Isolation Forest training script on individual transaction amounts."""
from pathlib import Path
import joblib
import pandas as pd
from sklearn.ensemble import IsolationForest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "dataset" / "transaction_amounts.csv"
OUT = ROOT / "models" / "anomaly_model.pkl"

def main():
    df = pd.read_csv(DATA)
    if "amount" not in df.columns or len(df) < 5:
        raise ValueError("CSV needs an amount column and at least 5 rows.")
    model = IsolationForest(contamination=0.15, random_state=42)
    model.fit(df[["amount"]])
    OUT.parent.mkdir(exist_ok=True)
    joblib.dump(model, OUT)
    print(f"Model saved: {OUT}")

if __name__ == "__main__":
    main()
