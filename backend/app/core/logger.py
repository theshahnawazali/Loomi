import logging
import os
import sys

LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


_configured = False

def configured_logging(level : str | None = None):
    """Set up logging once for the whole process. Safe to call more than once."""
    global _configured
    if _configured:
        return

    level = (level or os.getenv("LOG_LEVEL", "INFO")).upper()

    # Log to stdout, so `docker compose logs` shows everything
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter(LOG_FORMAT,DATE_FORMAT))

    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(level)

    # These libraries are very noisy at DEBUG and INFO level
    for name in ("httpx", "httpcore", "hpack", "urllib3"):
        logging.getLogger(name).setLevel(logging.WARNING)    

    _configured = True



def get_logger(name: str) -> logging.Logger:
    """Use as: logger = get_logger(__name__)"""
    return logging.getLogger(name)