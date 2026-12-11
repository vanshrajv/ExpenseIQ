"""Optional demo training script using dataset/monthly_expenses.csv."""
from pathlib import Path
import joblib
import pandas as pd
from sklearn.linear_model import LinearRegression

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "dataset" / "monthly_expenses.csv"
OUT = ROOT / "models" / "expense_model.pkl"

def main():
    df = pd.read_csv(DATA)
    if not {"month_index", "total_expense"}.issubset(df.columns) or len(df) < 3:
        raise ValueError("CSV needs month_index and total_expense columns, with at least 3 rows.")
    model = LinearRegression().fit(df[["month_index"]], df["total_expense"])
    OUT.parent.mkdir(exist_ok=True)
    joblib.dump(model, OUT)
    print(f"Model saved: {OUT}")

if __name__ == "__main__":
    main()
