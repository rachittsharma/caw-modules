import os
import logging
import json
import re
from datetime import datetime, timezone

LOG_LEVEL_ENV = os.getenv("LOG_LEVEL", "INFO").upper()

logger = logging.getLogger("linkops")
logger.setLevel(getattr(logging, LOG_LEVEL_ENV, logging.INFO))

def sanitize_value(v):
    if isinstance(v, str):
        # Escape newlines and carriage returns to prevent log injection/forgery
        return re.sub(r'[\r\n]', '\\n', v)
    return v

if not logger.handlers:
    handler = logging.StreamHandler()
    class JSONFormatter(logging.Formatter):
        def format(self, record):
            data = {
                "ts": datetime.now(timezone.utc).isoformat(),
                "level": record.levelname.lower(),
                "msg": sanitize_value(record.getMessage()),
            }
            if hasattr(record, "extra_data"):
                sanitized_extra = {k: sanitize_value(v) for k, v in record.extra_data.items()}
                data.update(sanitized_extra)
            return json.dumps(data)
    handler.setFormatter(JSONFormatter())
    logger.addHandler(handler)
