from datetime import datetime, timezone

from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    is_locked = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    login_history = db.relationship("LoginHistory", back_populates="user", cascade="all, delete-orphan")

    @property
    def suspicious_count(self):
        return sum(1 for login in self.login_history if login.login_status == "Suspicious")

    @property
    def failed_count(self):
        return sum(1 for login in self.login_history if login.login_status == "Failed")


class LoginHistory(db.Model):
    __tablename__ = "login_history"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    ip_address = db.Column(db.String(64), nullable=False)
    country = db.Column(db.String(120), nullable=True)
    city = db.Column(db.String(120), nullable=True)
    device_fingerprint = db.Column(db.Text, nullable=True)
    login_status = db.Column(db.String(30), nullable=False)
    risk_score = db.Column(db.Integer, nullable=False)
    risk_reasons = db.Column(db.Text, nullable=True)
    login_time = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False, index=True)

    user = db.relationship("User", back_populates="login_history")

    @property
    def location(self):
        parts = [part for part in (self.city, self.country) if part and part != "Unknown"]
        return ", ".join(parts) if parts else "Unknown"

    @property
    def risk_level(self):
        if self.risk_score >= 60:
            return "high"
        if self.risk_score >= 30:
            return "medium"
        return "low"
