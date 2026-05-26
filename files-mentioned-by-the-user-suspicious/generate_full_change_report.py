from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


OUT = Path("Suspicious_Login_Detection_Full_Change_Report.pdf").resolve()


def add_paragraph(story, styles, text, style="Body"):
    story.append(Paragraph(text, styles[style]))


def add_bullets(story, styles, items):
    for item in items:
        add_paragraph(story, styles, f"- {item}", "Body")


def styled_table(rows, styles, col_widths):
    table = Table(
        [[Paragraph(str(cell), styles["Cell"]) for cell in row] for row in rows],
        colWidths=col_widths,
    )
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f766e")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#d0d5dd")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return table


def build_report():
    doc = SimpleDocTemplate(
        str(OUT),
        pagesize=A4,
        rightMargin=42,
        leftMargin=42,
        topMargin=46,
        bottomMargin=42,
    )
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="Section",
            parent=styles["Heading2"],
            textColor=colors.HexColor("#0f766e"),
            spaceBefore=14,
            spaceAfter=8,
        )
    )
    styles.add(ParagraphStyle(name="Small", parent=styles["BodyText"], fontSize=8.4, leading=11))
    styles.add(ParagraphStyle(name="Body", parent=styles["BodyText"], fontSize=9.5, leading=13))
    styles.add(ParagraphStyle(name="Cell", parent=styles["BodyText"], fontSize=8, leading=10))

    story = []
    story.append(Paragraph("Suspicious Login Detection System", styles["Title"]))
    story.append(Paragraph("Full Application Change Report", styles["Heading2"]))
    story.append(Spacer(1, 8))

    add_paragraph(
        story,
        styles,
        "This report summarizes all work completed from the beginning of the project, "
        "including each major feature created, the purpose of each interface, backend "
        "module, database component, and the later improvements merged from the v2 files.",
    )
    add_paragraph(
        story,
        styles,
        "Project location: /Users/moses/Documents/Codex/2026-05-26/files-mentioned-by-the-user-suspicious",
        "Small",
    )
    add_paragraph(story, styles, "Current local app: http://127.0.0.1:5004", "Small")

    add_paragraph(story, styles, "1. Original Goal", "Section")
    add_paragraph(
        story,
        styles,
        "The project began from the Suspicious Login Detection System Implementation Guide PDF. "
        "The goal was to turn the guide into a working Flask web application that detects "
        "suspicious login attempts using authentication plus contextual checks such as Geo-IP "
        "location and browser/device fingerprinting.",
    )

    add_paragraph(story, styles, "2. Application Created", "Section")
    add_bullets(
        story,
        styles,
        [
            "A Flask web application was scaffolded and built from scratch.",
            "The app uses SQLite by default so it can run locally without requiring MySQL setup.",
            "The code was organized into app setup, routes, models, risk scoring, Geo-IP lookup, fingerprint handling, templates, CSS, JavaScript, and database schema.",
            "A local Python virtual environment was created and dependencies were installed.",
        ],
    )

    add_paragraph(story, styles, "3. Main Features Implemented", "Section")
    add_bullets(
        story,
        styles,
        [
            "User registration",
            "User login",
            "Password hashing using Werkzeug",
            "Session handling using Flask-Login",
            "IP address collection from request headers or remote address",
            "Geo-IP lookup support through ipapi",
            "Browser/device fingerprint collection",
            "Hashed fingerprint normalization",
            "Login history storage",
            "Failed login logging",
            "Rule-based suspicious login risk scoring",
            "Suspicious login alert messages",
            "Day-to-day user dashboard",
            "Alerts page for suspicious and failed login events",
            "Admin monitoring panel",
            "Admin user management table",
            "Admin lock/unlock account action",
            "Shared navigation connecting Access, User, and Admin areas",
            "UI progress/status page",
            "Responsive dark UI styling",
            "SQLite schema and automatic table creation",
            "Automatic database migration for the new is_locked field",
            "README and requirements file",
        ],
    )

    add_paragraph(story, styles, "4. UI Pages Created", "Section")
    story.append(
        styled_table(
            [
                ["Area", "Page", "Route", "Purpose"],
                ["Access", "Login", "/login", "Allows existing users to sign in. Captures hidden device fingerprint and runs risk checks after password verification."],
                ["Access", "Register", "/register", "Allows new users to create accounts with username, email, and password. Enforces required fields and minimum password length."],
                ["User", "Dashboard", "/dashboard", "Shows daily user login activity, total logins, suspicious count, failed count, IP, location, risk score, and reasons."],
                ["User", "Alerts", "/alerts", "Shows suspicious and failed login records for the current user. Provides a clean empty state when there are no alerts."],
                ["Admin", "Admin Monitoring", "/admin", "Allows admin users to view users, account status, login records, risk scores, suspicious counts, failed counts, and lock/unlock users."],
                ["Shared", "UI Progress", "/progress", "Lists all application interfaces and whether they are complete, grouped by Access, Daily User, Admin, and Shared side."],
            ],
            styles,
            [0.75 * inch, 1.15 * inch, 0.85 * inch, 3.6 * inch],
        )
    )

    add_paragraph(story, styles, "5. Backend Files Created or Updated", "Section")
    story.append(
        styled_table(
            [
                ["File", "What it is for"],
                ["app.py", "Creates the Flask app, initializes database and login manager, registers routes, creates admin CLI command, and runs startup schema migration for is_locked."],
                ["routes.py", "Contains all web routes: index, register, login, dashboard, alerts, progress, admin, admin lock/unlock, and logout. It also records login attempts."],
                ["models.py", "Defines database models: User and LoginHistory. Stores account details, admin/locked status, login history, location helper, and risk level helper."],
                ["risk_engine.py", "Contains the rule-based scoring engine that flags new device, new country, new IP, and repeated failed attempts."],
                ["geoip.py", "Extracts client IP and performs Geo-IP lookup. Local/private addresses return Development/Local Network."],
                ["fingerprint.py", "Normalizes and hashes device/browser fingerprint values before storage."],
                ["config.py", "Stores application configuration, database URI, secret key, Geo-IP timeout, and secure session cookie settings."],
                ["requirements.txt", "Lists Python dependencies needed to run the app."],
                ["README.md", "Explains how to install dependencies, run the app, and create an admin account."],
            ],
            styles,
            [1.35 * inch, 5.0 * inch],
        )
    )

    story.append(PageBreak())
    add_paragraph(story, styles, "6. Template and Static Files Created or Updated", "Section")
    story.append(
        styled_table(
            [
                ["File", "What it is for"],
                ["templates/base.html", "Shared HTML layout and navigation. Shows Access links for visitors, User links for logged-in users, and Admin links for admins."],
                ["templates/login.html", "Login form UI with username/email, password, hidden fingerprint field, and links to register/progress."],
                ["templates/register.html", "Registration form UI with username, email, password, validation support, and links to login/progress."],
                ["templates/dashboard.html", "User dashboard table and metric cards for login history, suspicious attempts, failed attempts, and risk reasons."],
                ["templates/alerts.html", "Alerts interface showing suspicious and failed login attempts for the current user."],
                ["templates/admin.html", "Admin interface with user table, account status, lock/unlock actions, and recent login records."],
                ["templates/progress.html", "Progress/status page showing every interface created and whether it is complete."],
                ["static/css/styles.css", "Dark responsive UI styling for navigation, forms, tables, metric cards, badges, risk colors, alerts, and mobile layout."],
                ["static/js/fingerprint.js", "Collects browser/device attributes and writes a stable hashed fingerprint value into the login form."],
            ],
            styles,
            [1.65 * inch, 4.7 * inch],
        )
    )

    add_paragraph(story, styles, "7. Database Work", "Section")
    add_bullets(
        story,
        styles,
        [
            "Created database/schema.sql describing users and login_history tables.",
            "Created local SQLite database: database/suspicious_login.db.",
            "Users table stores username, email, hashed password, admin status, locked status, and creation date.",
            "Login history table stores user id, IP address, country, city, device fingerprint, login status, risk score, risk reasons, and timestamp.",
            "Added automatic migration so existing databases get the is_locked column without deleting old data.",
        ],
    )

    add_paragraph(story, styles, "8. Risk Detection Logic", "Section")
    story.append(
        styled_table(
            [
                ["Risk Factor", "Score", "Purpose"],
                ["New device fingerprint", "35", "Detects sign-in from a browser/device not previously seen for that user."],
                ["New country", "40", "Detects sign-in from a new country compared with the user login history."],
                ["New IP address", "15", "Raises risk when the IP has not been seen before for that user."],
                ["Multiple recent failed attempts", "30", "Raises risk when recent login history contains repeated failures."],
                ["Suspicious threshold", "60", "Any score of 60 or more is classified as Suspicious."],
            ],
            styles,
            [2.0 * inch, 0.75 * inch, 3.6 * inch],
        )
    )

    add_paragraph(story, styles, "9. v2 Improvements Reviewed and Merged", "Section")
    add_bullets(
        story,
        styles,
        [
            "Merged improved dark UI styling from the v2 files.",
            "Merged cleaner form UX with placeholders and autofocus.",
            "Merged admin account lock/unlock behavior.",
            "Merged admin users table showing username, email, admin status, locked/active status, registration date, and actions.",
            "Merged risk-level display helpers and risk color classes.",
            "Merged table wrappers for better responsive layout.",
            "Merged improved empty alert state.",
            "Merged stronger fingerprint normalization and hashing.",
            "Merged environment-based configuration support while keeping the existing database path.",
            "Merged secure session cookie configuration.",
        ],
    )

    add_paragraph(story, styles, "10. Verification Completed", "Section")
    add_bullets(
        story,
        styles,
        [
            "Python files compile successfully.",
            "Routes are registered, including /admin/toggle-lock/<user_id>.",
            "Registration works.",
            "Short passwords are rejected.",
            "Login works.",
            "Failed password attempts are logged.",
            "Admin page renders correctly.",
            "Admin lock/unlock works.",
            "Browser verification passed for register, dashboard, and admin monitoring.",
            "Current app is running at http://127.0.0.1:5004.",
        ],
    )

    add_paragraph(story, styles, "11. Admin Test Account", "Section")
    add_paragraph(story, styles, "A local admin account was created for testing the admin side:")
    add_bullets(story, styles, ["Username: admin", "Password: adminpass123"])
    add_paragraph(
        story,
        styles,
        "This account is for local development/testing only. For a real deployment, change the password and set SECRET_KEY securely through the environment.",
        "Small",
    )

    doc.build(story)
    print(OUT)


if __name__ == "__main__":
    build_report()
