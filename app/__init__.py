from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager

from config import Config

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'warning'

def create_app(config_class: type[Config] | None = None) -> Flask:
    app = Flask(__name__)
    config_to_use = config_class or Config
    app.config.from_object(config_to_use)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    from .main import main_bp
    app.register_blueprint(main_bp)

    from .auth import auth_bp
    app.register_blueprint(auth_bp)

    from .masters import masters_bp
    app.register_blueprint(masters_bp, url_prefix='/masters')

    from .refunds import refunds_bp
    app.register_blueprint(refunds_bp, url_prefix='/refunds')

    from .reports import reports_bp
    app.register_blueprint(reports_bp, url_prefix='/reports')

    from app import models # Import models to ensure they are registered with SQLAlchemy

    return app
