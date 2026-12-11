import os

class Config:
    SECRET_KEY = os.getenv(
        "CLIENT_SECRET_KEY",
        "temporary-client-development-secret"
    )

    API_BASE_URL = os.getenv(
        "API_BASE_URL",
        "http://127.0.0.1:5001/api"
    )

    SESSION_TYPE = "filesystem"
    SESSION_PERMANENT = False
    SESSION_USE_SIGNER = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
