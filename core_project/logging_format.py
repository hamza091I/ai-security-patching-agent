"""Formats log records as single-line JSON so log tools can search them."""
import json
import logging

_SKIP = set(logging.LogRecord("", 0, "", 0, "", (), None).__dict__) | {"message", "asctime"}


class JsonFormatter(logging.Formatter):
    def format(self, record):
        payload = {"level": record.levelname, "logger": record.name, "event": record.getMessage(), "time": self.formatTime(record)}
        payload.update({key: value for key, value in record.__dict__.items() if key not in _SKIP})
        if record.exc_info:
            payload["error"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str)
