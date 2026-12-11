import os
from datetime import date, datetime
from collections import defaultdict
from dotenv import load_dotenv
from flask import Flask, render_template, redirect, url_for, request, flash, Response
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_bcrypt import Bcrypt
from config import Config
from database.db import db
from database.models import User, Transaction, Budget
from ml_engine.preprocessing import categorize_description
from ml_engine.prediction import forecast_monthly_expense
from ml_engine.anomaly import detect_anomalies
load_dotenv()
app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

with app.app_context():
    db.create_all()

def pdf_text(value):
    return str(value).encode("ascii", "replace").decode("ascii").replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

def build_transactions_pdf(username, items):
    page_size = 38
    pages = [items[index:index + page_size] for index in range(0, len(items), page_size)] or [[]]

    objects = {
        1: "<< /Type /Catalog /Pages 2 0 R >>",
        3: "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        4: "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>",
    }
    page_refs = []

    for page_index, page_items in enumerate(pages):
        page_id = 5 + (page_index * 2)
        content_id = page_id + 1
        page_refs.append(f"{page_id} 0 R")
        commands = [
            "BT",
            "/F2 16 Tf",
            "50 744 Td",
            f"(ExpenseIQ - Transactions) Tj",
            "ET",
            "BT",
            "/F1 10 Tf",
            "50 724 Td",
            f"(Account: {pdf_text(username)}) Tj",
            "ET",
            "BT",
            "/F2 9 Tf",
            "50 694 Td",
            "(Date         Title                         Type       Category              Amount INR) Tj",
            "ET",
            "0.75 w",
        ]

        y = 680
        if not page_items:
            commands.extend(["BT", "/F1 9 Tf", f"50 {y} Td", "(No transactions found) Tj", "ET"])
        else:
            for transaction in page_items:
                title = pdf_text(transaction.title)[:28]
                category = pdf_text(transaction.category)[:18]
                line = (
                    f"{transaction.date.isoformat()}  {title:<28}  "
                    f"{transaction.transaction_type.title():<9}  {category:<20}  "
                    f"{transaction.amount:.2f}"
                )
                commands.extend(["BT", "/F1 9 Tf", f"50 {y} Td", f"({pdf_text(line)}) Tj", "ET"])
                y -= 15

        stream = "\n".join(commands).encode("ascii")
        objects[page_id] = (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            f"/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {content_id} 0 R >>"
        )
        objects[content_id] = f"<< /Length {len(stream)} >>\nstream\n".encode("ascii") + stream + b"\nendstream"

    objects[2] = f"<< /Type /Pages /Kids [{' '.join(page_refs)}] /Count {len(pages)} >>"

    pdf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0] * (max(objects) + 1)
    for object_id in range(1, max(objects) + 1):
        offsets[object_id] = len(pdf)
        pdf.extend(f"{object_id} 0 obj\n".encode("ascii"))
        value = objects[object_id]
        pdf.extend(value if isinstance(value, bytes) else value.encode("ascii"))
        pdf.extend(b"\nendobj\n")

    xref_offset = len(pdf)
    pdf.extend(f"xref\n0 {len(offsets)}\n".encode("ascii"))
    pdf.extend(b"0000000000 65535 f \n")
    for object_id in range(1, len(offsets)):
        pdf.extend(f"{offsets[object_id]:010d} 00000 n \n".encode("ascii"))
    pdf.extend(
        f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\n"
        f"startxref\n{xref_offset}\n%%EOF\n".encode("ascii")
    )
    return bytes(pdf)

@app.route("/")
def home():
    return redirect(url_for("dashboard") if current_user.is_authenticated else url_for("login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not username or not email or len(password) < 6:
            flash("Enter all details. Password must contain at least 6 characters.", "danger")
        elif User.query.filter_by(email=email).first():
            flash("This email is already registered.", "danger")
        else:
            user = User(username=username, email=email,
                        password_hash=bcrypt.generate_password_hash(password).decode("utf-8"))
            db.session.add(user)
            db.session.commit()
            login_user(user)
            return redirect(url_for("dashboard"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user and bcrypt.check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    records = Transaction.query.filter_by(user_id=current_user.id).order_by(Transaction.date.desc()).all()
    income = sum(t.amount for t in records if t.transaction_type == "income")
    expense = sum(t.amount for t in records if t.transaction_type == "expense")
    category_totals = defaultdict(float)
    for t in records:
        if t.transaction_type == "expense":
            category_totals[t.category] += t.amount
    return render_template("dashboard.html", income=income, expense=expense,
                           balance=income-expense, recent=records[:8],
                           categories=dict(category_totals))

@app.route("/transactions", methods=["GET", "POST"])
@login_required
def transactions():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        kind = request.form.get("transaction_type", "expense")
        category = request.form.get("category", "").strip()
        try:
            amount = float(request.form.get("amount", "0"))
            tx_date = datetime.strptime(request.form.get("date", ""), "%Y-%m-%d").date()
        except (ValueError, TypeError):
            flash("Enter a valid amount and date.", "danger")
            return redirect(url_for("transactions"))
        if not title or amount <= 0 or kind not in ("income", "expense"):
            flash("Check transaction details.", "danger")
        else:
            if not category:
                category = categorize_description(title)
            db.session.add(Transaction(user_id=current_user.id, title=title, amount=amount,
                                       category=category, transaction_type=kind, date=tx_date))
            db.session.commit()
            flash("Transaction added successfully.", "success")
        return redirect(url_for("transactions"))
    items = Transaction.query.filter_by(user_id=current_user.id).order_by(Transaction.date.desc()).all()
    return render_template("transactions.html", transactions=items, today=date.today().isoformat())

@app.post("/transactions/<int:tx_id>/delete")
@login_required
def delete_transaction(tx_id):
    tx = Transaction.query.filter_by(id=tx_id, user_id=current_user.id).first_or_404()
    db.session.delete(tx)
    db.session.commit()
    flash("Transaction deleted.", "success")
    return redirect(url_for("transactions"))

@app.route("/analytics")
@login_required
def analytics():
    items = Transaction.query.filter_by(user_id=current_user.id, transaction_type="expense").all()
    categories = defaultdict(float)
    monthly = defaultdict(float)
    for t in items:
        categories[t.category] += t.amount
        monthly[t.date.strftime("%Y-%m")] += t.amount
    return render_template("analytics.html", categories=dict(categories), months=dict(sorted(monthly.items())))

@app.route("/predictions")
@login_required
def predictions():
    items = Transaction.query.filter_by(user_id=current_user.id, transaction_type="expense").all()
    forecast = forecast_monthly_expense([(t.date, t.amount) for t in items])
    anomalies = detect_anomalies(items)
    return render_template("predictions.html", forecast=forecast, anomalies=anomalies)

@app.route("/budgets", methods=["GET", "POST"])
@login_required
def budgets():
    current_month = date.today().strftime("%Y-%m")
    if request.method == "POST":
        category = request.form.get("category", "").strip()
        month = request.form.get("month", current_month)
        try:
            amount = float(request.form.get("amount", "0"))
            datetime.strptime(month, "%Y-%m")
        except ValueError:
            amount = 0
        if category and amount > 0:
            item = Budget.query.filter_by(user_id=current_user.id, category=category, month=month).first()
            if item:
                item.amount = amount
            else:
                db.session.add(Budget(user_id=current_user.id, category=category, amount=amount, month=month))
            db.session.commit()
            flash("Budget saved.", "success")
        else:
            flash("Enter a valid category, month and amount.", "danger")
        return redirect(url_for("budgets"))
    budgets = Budget.query.filter_by(user_id=current_user.id).order_by(Budget.month.desc()).all()
    spent = defaultdict(float)
    for t in Transaction.query.filter_by(user_id=current_user.id, transaction_type="expense").all():
        spent[(t.date.strftime("%Y-%m"), t.category)] += t.amount
    return render_template("budgets.html", budgets=budgets, spent=spent, current_month=current_month)

@app.get("/export.csv")
@login_required
def export_csv():
    items = Transaction.query.filter_by(user_id=current_user.id).order_by(Transaction.date.desc()).all()
    rows = ["date,title,type,category,amount"]
    for t in items:
        title = '"' + t.title.replace('"', '""') + '"'
        category = '"' + t.category.replace('"', '""') + '"'
        rows.append(f'{t.date},{title},{t.transaction_type},{category},{t.amount}')
    return Response("\n".join(rows), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=expenseiq-transactions.csv"})

@app.get("/export.pdf")
@login_required
def export_pdf():
    items = Transaction.query.filter_by(user_id=current_user.id).order_by(Transaction.date.desc()).all()
    pdf = build_transactions_pdf(current_user.username, items)

    return Response(
        pdf,
        mimetype="application/pdf",
        headers={"Content-Disposition": "attachment; filename=expenseiq-transactions.pdf"},
    )

if __name__ == "__main__":
    app.run(debug=True)
