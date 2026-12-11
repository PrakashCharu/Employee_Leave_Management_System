from dotenv import load_dotenv
load_dotenv()

from flask import Flask
from flask_session import Session
from flask_wtf.csrf import CSRFProtect
from .config import Config

session = Session()
csrf = CSRFProtect()

def create_app():
    app = Flask(__name__)

    app.config.from_object(Config)

    session.init_app(app)
    csrf.init_app(app)

    from .routes import client_bp
    app.register_blueprint(client_bp)

    return app
