
import os
from datetime import timedelta


class Config:

    # Application security
    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "temporary-development-secret"
    )

    # JWT configuration
    JWT_SECRET_KEY = os.getenv(
        "JWT_SECRET_KEY",
        "temporary-development-jwt-secret"
    )

    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=30)

    # Database configuration
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "sqlite:///leave_management.db"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Cache configuration
    CACHE_TYPE = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT = 60
