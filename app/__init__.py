
from flask import Flask, jsonify

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect

from config import Config


# Initialize extensions
db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
csrf = CSRFProtect()


def create_app(test_config=None):

    app = Flask(__name__)

    # Load application configuration
    app.config.from_object(Config)
    if test_config is not None:
        app.config.update(test_config)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)

    # Login configuration
    login_manager.login_view = "auth.login"
    login_manager.login_message = (
        "Please log in to access this page."
    )
    login_manager.login_message_category = "error"

    # Session protection
    login_manager.session_protection = "strong"

    # Import models
    from app import models
    from app.models import User

    # Load authenticated users
    @login_manager.user_loader
    def load_user(user_id):
        if not isinstance(user_id, str):
            return None

        parts = user_id.split(":", 1)
        try:
            database_id = int(parts[0])
        except (ValueError, TypeError):
            return None

        user = db.session.get(User, database_id)
        if not user:
            return None

        if len(parts) == 1:
            return user if user.session_version == 1 else None

        try:
            session_version = int(parts[1])
        except (ValueError, TypeError):
            return None

        return user if user.session_version == session_version else None

    # Register authentication routes
    from app.routes.auth import auth
    app.register_blueprint(auth)

    # Register main application routes
    from app.routes.main import main
    app.register_blueprint(main)

    # Health check
    @app.route("/health")
    def health():

        return jsonify({
            "status": "healthy",
            "application": "Personal Finance Manager"
        }), 200

    return app
