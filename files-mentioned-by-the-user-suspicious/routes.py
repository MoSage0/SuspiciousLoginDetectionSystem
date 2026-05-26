from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash

from fingerprint import normalize_fingerprint
from geoip import get_client_ip, lookup_ip
from models import LoginHistory, User, db
from risk_engine import evaluate_login


main = Blueprint("main", __name__)


def _record_login(user, ip_address, geo_data, fingerprint, status, score, reasons):
    record = LoginHistory(
        user=user,
        ip_address=ip_address,
        country=geo_data.get("country"),
        city=geo_data.get("city"),
        device_fingerprint=fingerprint,
        login_status=status,
        risk_score=score,
        risk_reasons=", ".join(reasons) if isinstance(reasons, list) else reasons,
    )
    db.session.add(record)
    db.session.commit()
    return record


def _admin_required():
    if not current_user.is_admin:
        flash("Admin access is required.", "danger")
        return redirect(url_for("main.dashboard"))
    return None


@main.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    return redirect(url_for("main.login"))


@main.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        errors = []
        if not username:
            errors.append("Username is required.")
        if not email:
            errors.append("Email is required.")
        if not password:
            errors.append("Password is required.")
        elif len(password) < 8:
            errors.append("Password must be at least 8 characters.")

        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template("register.html")

        existing_user = User.query.filter((User.username == username) | (User.email == email)).first()
        if existing_user:
            flash("Username or email already exists.", "danger")
            return render_template("register.html")

        user = User(username=username, email=email, password_hash=generate_password_hash(password))
        db.session.add(user)
        db.session.commit()
        flash("Registration successful. Please sign in.", "success")
        return redirect(url_for("main.login"))

    return render_template("register.html")


@main.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        identifier = request.form.get("identifier", "").strip()
        password = request.form.get("password", "")
        fingerprint = normalize_fingerprint(request.form.get("fingerprint", ""))
        ip_address = get_client_ip(request)
        geo_data = lookup_ip(ip_address)

        user = User.query.filter((User.username == identifier) | (User.email == identifier.lower())).first()
        if not user:
            flash("Invalid username/email or password.", "danger")
            return render_template("login.html")

        if not check_password_hash(user.password_hash, password):
            _record_login(user, ip_address, geo_data, fingerprint, "Failed", 100, ["Invalid password"])
            flash("Invalid username/email or password.", "danger")
            return render_template("login.html")

        if user.is_locked:
            flash("This account has been locked. Contact an administrator.", "danger")
            return render_template("login.html")

        result = evaluate_login(user, ip_address, geo_data, fingerprint)
        _record_login(user, ip_address, geo_data, fingerprint, result["status"], result["score"], result["reasons"])

        login_user(user)
        if result["status"] == "Suspicious":
            flash(f"Suspicious login detected: {', '.join(result['reasons'])}.", "warning")
        else:
            flash("Login successful.", "success")
        return redirect(url_for("main.dashboard"))

    return render_template("login.html")


@main.route("/dashboard")
@login_required
def dashboard():
    recent_logins = (
        LoginHistory.query.filter_by(user_id=current_user.id)
        .order_by(LoginHistory.login_time.desc())
        .limit(10)
        .all()
    )
    total_logins = LoginHistory.query.filter_by(user_id=current_user.id).count()
    suspicious_count = LoginHistory.query.filter_by(user_id=current_user.id, login_status="Suspicious").count()
    failed_count = LoginHistory.query.filter_by(user_id=current_user.id, login_status="Failed").count()
    return render_template(
        "dashboard.html",
        recent_logins=recent_logins,
        total_logins=total_logins,
        suspicious_count=suspicious_count,
        failed_count=failed_count,
    )


@main.route("/alerts")
@login_required
def alerts():
    alert_records = (
        LoginHistory.query.filter(
            LoginHistory.user_id == current_user.id,
            LoginHistory.login_status.in_(["Suspicious", "Failed"]),
        )
        .order_by(LoginHistory.login_time.desc())
        .limit(50)
        .all()
    )
    return render_template("alerts.html", alert_records=alert_records)


@main.route("/progress")
def progress():
    interfaces = [
        {"name": "Login Page", "route": "main.login", "status": "Complete", "area": "Access"},
        {"name": "Registration Page", "route": "main.register", "status": "Complete", "area": "Access"},
        {"name": "User Dashboard", "route": "main.dashboard", "status": "Complete", "area": "Daily User"},
        {"name": "Alert Interface", "route": "main.alerts", "status": "Complete", "area": "Daily User"},
        {"name": "Admin Panel", "route": "main.admin", "status": "Complete", "area": "Admin"},
        {"name": "Shared Base Layout", "route": "main.progress", "status": "Complete", "area": "Shared"},
    ]
    return render_template("progress.html", interfaces=interfaces)


@main.route("/admin")
@login_required
def admin():
    redirect_response = _admin_required()
    if redirect_response:
        return redirect_response

    login_records = LoginHistory.query.order_by(LoginHistory.login_time.desc()).limit(100).all()
    users = User.query.order_by(User.created_at.desc()).all()
    suspicious_count = LoginHistory.query.filter_by(login_status="Suspicious").count()
    failed_count = LoginHistory.query.filter_by(login_status="Failed").count()
    total_users = User.query.count()
    return render_template(
        "admin.html",
        login_records=login_records,
        users=users,
        suspicious_count=suspicious_count,
        failed_count=failed_count,
        total_users=total_users,
    )


@main.route("/admin/toggle-lock/<int:user_id>", methods=["POST"])
@login_required
def toggle_lock(user_id):
    redirect_response = _admin_required()
    if redirect_response:
        return redirect_response

    user = db.session.get(User, user_id)
    if not user:
        abort(404)

    if user.id == current_user.id:
        flash("You cannot lock your own account.", "danger")
        return redirect(url_for("main.admin"))

    user.is_locked = not user.is_locked
    db.session.commit()
    state = "locked" if user.is_locked else "unlocked"
    flash(f"Account for '{user.username}' has been {state}.", "info")
    return redirect(url_for("main.admin"))


@main.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been signed out.", "info")
    return redirect(url_for("main.login"))
