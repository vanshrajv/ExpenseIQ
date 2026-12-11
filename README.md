# 💰 ExpenseIQ – AI-Powered Expense Pattern Predictor

**ExpenseIQ** is an intelligent personal finance management application that helps users track expenses, understand spending habits, predict future expenses, and identify unusual financial activities using Machine Learning.

## 🚀 Features

- 🔐 **User Authentication** – Secure registration and login with password hashing.
- 💸 **Expense Tracking** – Add, view, and delete income and expense transactions.
- 📊 **Interactive Dashboard** – View income, expenses, and remaining balance.
- 🤖 **AI Expense Categorization** – Automatically suggests expense categories.
- 📈 **Expense Prediction** – Uses Linear Regression to estimate next month's expenses.
- 🚨 **Anomaly Detection** – Uses Isolation Forest to identify unusual transactions.
- 🎯 **Budget Management** – Set monthly category-wise budgets and monitor spending.
- 📉 **Data Visualization** – Interactive charts using Chart.js.
- 📁 **CSV Export** – Export transaction history.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| SQLite | Database |
| HTML5 | Page structure |
| CSS3 | Styling |
| Bootstrap 5 | Responsive UI |
| JavaScript | Frontend functionality |
| Chart.js | Data visualization |
| Scikit-learn | Machine Learning |
| Pandas & NumPy | Data processing |
| Flask-Bcrypt | Password hashing |

## 📂 Project Structure

```text
ExpenseIQ/
│
├── app.py
├── config.py
├── requirements.txt
├── .env.example
├── README.md
│
├── database/
│   ├── __init__.py
│   ├── db.py
│   └── models.py
│
├── ml_engine/
│   ├── __init__.py
│   ├── preprocessing.py
│   ├── prediction.py
│   ├── anomaly.py
│   ├── train_prediction.py
│   ├── train_anomaly.py
│   └── evaluation.py
│
├── models/
├── dataset/
│   ├── monthly_expenses.csv
│   └── transaction_amounts.csv
│
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── transactions.html
│   ├── analytics.html
│   ├── predictions.html
│   └── budgets.html
│
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── dashboard.js
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/ExpenseIQ.git
cd ExpenseIQ
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

**Windows CMD:**

```cmd
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Copy the example file:

```cmd
copy .env.example .env
```

Generate a secret key:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Add the generated key to `.env`:

```env
SECRET_KEY=your-generated-secret-key
```

### 6. Run the application

```bash
python app.py
```

Open your browser:

```text
http://127.0.0.1:5000
```

## 🧠 Machine Learning Algorithms

| Algorithm | Application |
|---|---|
| Linear Regression | Monthly expense prediction |
| Isolation Forest | Unusual transaction detection |
| Rule-based classification | Automatic expense categorization |

## 🔮 Future Improvements

- AI-powered financial recommendations
- Advanced spending pattern analysis
- Recurring expense detection
- PDF financial reports
- Email notifications
- Cloud database integration
- Mobile-friendly PWA

## 🎯 Project Objective

The main objective of ExpenseIQ is to make personal financial management smarter by combining expense tracking, data visualization, and Machine Learning.

## 👨‍💻 Author

**Vansh Raj**

Computer Science and Engineering Student

## 📄 License

This project is available under the MIT License.
