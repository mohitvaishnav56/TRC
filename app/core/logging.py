import json
from copy import deepcopy
from datetime import UTC, datetime
from logging import Formatter, LogRecord
from logging.config import dictConfig

from app.core.config import Settings


class BaseFormatter(Formatter):
    def formatTime(self, record: LogRecord, datefmt: str | None = None) -> str:
        timestamp = record.created
        utc_datetime = datetime.fromtimestamp(timestamp, UTC)
        return utc_datetime.isoformat(timespec="milliseconds").replace("+00:00", "Z")


class TextFormatter(BaseFormatter):
    pass


class JSONFormatter(BaseFormatter):
    def format(self, record: LogRecord) -> str:
        log = {
            "timestamp": self.formatTime(record),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info:
            log["exception"] = self.formatException(record.exc_info)
        return json.dumps(log, ensure_ascii=False)


LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "text": {
            "()": TextFormatter,
            "fmt": "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        },
        "json": {
            "()": JSONFormatter,
        },
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "stream": "ext://sys.stderr"}
    },
    "root": {"handlers": ["console"]},
    "loggers": {
        "app": {"level": "NOTSET", "handlers": [], "propagate": True},
        "uvicorn": {"level": "NOTSET", "handlers": [], "propagate": True},
        "uvicorn.error": {"level": "NOTSET", "handlers": [], "propagate": True},
        "uvicorn.access": {"level": "NOTSET", "handlers": [], "propagate": True},
    },
}


def configure_logging(conf: Settings) -> None:
    log_config = deepcopy(LOGGING_CONFIG)

    level = conf.LOG_LEVEL.value.upper()
    log_config["root"]["level"] = level
    log_config["handlers"]["console"]["level"] = level

    formatter_name = conf.LOG_FORMAT.value
    log_config["handlers"]["console"]["formatter"] = formatter_name

    dictConfig(log_config)
