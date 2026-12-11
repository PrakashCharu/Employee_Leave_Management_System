
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_caching import Cache

# Database extension
db = SQLAlchemy()

# Database migration extension
migrate = Migrate()

# JWT authentication extension
jwt = JWTManager()

# Caching extension
cache = Cache()