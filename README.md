# ExpenseIQ — AI Expense Pattern Predictor

A Flask-based personal finance tracker with authentication, SQLite storage, category suggestions, monthly expense forecasting, anomaly alerts, budgets, charts, and CSV export.

## Features
- User registration and login with hashed passwords
- Add and delete income/expense transactions
- Dashboard totals and category chart
- Rule-based automatic expense categorization
- Linear Regression monthly spending forecast (requires 3+ distinct months)
- Isolation Forest unusual-transaction alerts (requires 5+ expenses)
- Category budgets and spending progress
- Analytics charts, theme selection, CSV export, and PDF reports

## Setup (Windows CMD)
```cmd
cd /d "%USERPROFILE%\OneDrive\Desktop\AI-Expense-Pattern-Predictor"
python -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"
```
Paste the generated value into `.env`:
```env
SECRET_KEY=your-generated-secret
```
Run:
```cmd
python app.py
```
Open http://127.0.0.1:5000

## Optional ML demo training scripts
```cmd
python ml_engine\train_prediction.py
python ml_engine\train_anomaly.py
python ml_engine\evaluation.py
```
The app's live forecast and anomaly detection fit models from the signed-in user's own transaction history. The optional scripts train separate demonstration model files from the sample CSVs.

## Notes
- Forecasts are estimates, not financial advice. At least three distinct months of expense history are required.
- Anomaly alerts indicate unusual amounts only; they do not establish fraud.
- Change the development secret before deployment. Never commit `.env` or your database to a public repository.
