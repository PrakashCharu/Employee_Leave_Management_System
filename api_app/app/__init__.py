from dotenv import load_dotenv

load_dotenv()
import os
from flask import Flask
from .config import Config
from .extensions import db, migrate, jwt, cache
from .routes.health import health_bp
from . import models
from .routes.auth import auth_bp
from .routes.leaves import leaves_bp
from .utils.logger import configure_logging


def create_app():

    # Create Flask application
    app = Flask(__name__)

    # Load application configuration
    app.config.from_object(Config)
    configure_logging(app)

    # Ensure instance directory exists
    os.makedirs(app.instance_path, exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cache.init_app(app)

    # Register API blueprints
    app.register_blueprint(health_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(leaves_bp)

    return app