CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username VARCHAR(80) NOT NULL UNIQUE,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    is_admin BOOLEAN NOT NULL DEFAULT 0,
    is_locked BOOLEAN NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL
);

CREATE TABLE login_history (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    ip_address VARCHAR(64) NOT NULL,
    country VARCHAR(120),
    city VARCHAR(120),
    device_fingerprint TEXT,
    login_status VARCHAR(30) NOT NULL,
    risk_score INTEGER NOT NULL,
    risk_reasons TEXT,
    login_time DATETIME NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users (id)
);
