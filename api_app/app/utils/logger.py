import os
import logging
from logging.handlers import RotatingFileHandler

def configure_logging(app):
    """Configure rotating application log files."""

    log_directory = os.path.join(
        os.path.dirname(app.root_path),
        "logs"
    )

    os.makedirs(log_directory, exist_ok=True)

    log_file = os.path.join(log_directory, "api.log")

    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=1024 * 1024,
        backupCount=5,
        encoding="utf-8"
    )

    file_handler.setLevel(logging.INFO)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    file_handler.setFormatter(formatter)

    # Avoid adding duplicate handlers when the app is recreated.
    if not any(
        isinstance(handler, RotatingFileHandler)
        for handler in app.logger.handlers
    ):
        app.logger.addHandler(file_handler)

    app.logger.setLevel(logging.INFO)
