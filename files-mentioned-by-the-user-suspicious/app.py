import click
from flask import Flask
from flask_login import LoginManager
from sqlalchemy import inspect, text
from werkzeug.security import generate_password_hash

from config import Config
from models import User, db
from routes import main


login_manager = LoginManager()
login_manager.login_view = "main.login"
login_manager.login_message = "Please sign in to access that page."
login_manager.login_message_category = "warning"


def create_app(config_object=Config):
    app = Flask(__name__)
    app.config.from_object(config_object)

    db.init_app(app)
    login_manager.init_app(app)
    app.register_blueprint(main)

    with app.app_context():
        db.create_all()
        ensure_schema()

    register_cli_commands(app)
    return app


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def ensure_schema():
    inspector = inspect(db.engine)
    if "users" not in inspector.get_table_names():
        return

    user_columns = {column["name"] for column in inspector.get_columns("users")}
    if "is_locked" not in user_columns:
        db.session.execute(text("ALTER TABLE users ADD COLUMN is_locked BOOLEAN NOT NULL DEFAULT 0"))
        db.session.commit()


def register_cli_commands(app):
    @app.cli.command("create-admin")
    @click.argument("username")
    @click.argument("email")
    @click.argument("password")
    def create_admin(username, email, password):
        existing_user = User.query.filter((User.username == username) | (User.email == email.lower())).first()
        if existing_user:
            existing_user.is_admin = True
            db.session.commit()
            click.echo(f"Updated '{existing_user.username}' to admin.")
            return

        user = User(
            username=username,
            email=email.lower(),
            password_hash=generate_password_hash(password),
            is_admin=True,
        )
        db.session.add(user)
        db.session.commit()
        click.echo(f"Created admin user '{username}'.")


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
