# Suspicious Login Detection System

Flask implementation of the system described in the implementation guide. It combines password authentication, Geo-IP lookup, browser fingerprinting, login history, and a rule-based risk engine.

## Features

- User registration and login
- Werkzeug password hashing
- IP address collection
- Geo-IP lookup through ipapi
- Browser fingerprint capture
- Risk scoring for new device, new country, new IP, and repeated failed attempts
- User dashboard with login history
- Admin monitoring page

## Run Locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
flask --app app run --debug
```

Open `http://127.0.0.1:5000`.

Create an admin account when you want to use the monitoring page:

```bash
flask --app app create-admin admin admin@example.com strong-password
```

## Notes

The app uses SQLite by default so it can run immediately. To use MySQL, update `SQLALCHEMY_DATABASE_URI` in `config.py`.
