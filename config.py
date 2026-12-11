import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + str(BASE_DIR / "expenseiq.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
