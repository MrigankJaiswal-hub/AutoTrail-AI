# Unified JSON logger (CloudWatch friendly)
import json
import logging
import sys
from typing import Any

class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        base = {
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.args and isinstance(record.args, dict):
            base.update(record.args)  # type: ignore
        return json.dumps(base, ensure_ascii=False)

def configure_json_logging():
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    # Clear existing handlers (avoid duplicates in reload)
    root.handlers = []
    root.addHandler(handler)

def jlog(logger, message: str, **fields):
    # was: logger.info(message, extra={"args": fields})
    logger.info(message, extra={"fields": fields})
