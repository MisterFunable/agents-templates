"""
Structured logging configuration.
Logs to STDOUT in JSON format for Kubernetes.
"""
import logging
import json
import sys
from datetime import datetime, timezone

from .config import Config


# What every log record has. Anything else came from extra={...}.
_STANDARD = set(logging.makeLogRecord({}).__dict__) | {"message", "asctime"}


class JSONFormatter(logging.Formatter):
    """Format logs as JSON for structured logging."""

    def format(self, record):
        log_data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "service": Config.SERVICE_NAME,
            "logger": record.name,
        }

        # Add extra fields if present
        for key, value in record.__dict__.items():
            if key not in _STANDARD:
                log_data.setdefault(key, value)

        # Add exception if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_data, default=str)


def setup_logging():
    """
    Configure structured logging to STDOUT.
    Kubernetes will collect logs from STDOUT/STDERR.
    """
    # Create handler for STDOUT
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JSONFormatter())

    # Configure root logger
    logger = logging.getLogger()
    logger.addHandler(handler)
    logger.setLevel(getattr(logging, Config.LOG_LEVEL.upper()))

    # Reduce noise from uvicorn
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.error").setLevel(logging.INFO)

    return logger
