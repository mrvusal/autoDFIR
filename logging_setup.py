"""
core/logging_setup.py
---------------------
Centralized logging configuration for AutoDFIR.
"""

from __future__ import annotations

import logging
import logging.handlers
from pathlib import Path

from config import LOGS_DIR, DEFAULT_LOG_LEVEL

_CONFIGURED = False


class _ExactLevelFilter(logging.Filter):
    """Allow only records matching a specific level."""

    def __init__(self, level: int):
        super().__init__()
        self.level = level

    def filter(self, record: logging.LogRecord) -> bool:
        return record.levelno == self.level


def configure_logging(
    level: str = DEFAULT_LOG_LEVEL,
    logs_dir: Path = LOGS_DIR,
) -> None:
    """
    Configure AutoDFIR logging.
    Safe to call multiple times.
    """

    global _CONFIGURED

    if _CONFIGURED:
        return

    logs_dir.mkdir(parents=True, exist_ok=True)

    root = logging.getLogger("autodfir")
    root.setLevel(logging.DEBUG)
    root.propagate = False

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        "%Y-%m-%d %H:%M:%S",
    )

    console = logging.StreamHandler()
    console.setLevel(getattr(logging, level.upper(), logging.INFO))
    console.setFormatter(formatter)
    root.addHandler(console)

    all_handler = logging.handlers.RotatingFileHandler(
        logs_dir / "autodfir.log",
        maxBytes=5_000_000,
        backupCount=5,
        encoding="utf-8",
    )

    all_handler.setLevel(logging.DEBUG)
    all_handler.setFormatter(formatter)
    root.addHandler(all_handler)

    level_files = {
        logging.DEBUG: "debug.log",
        logging.INFO: "info.log",
        logging.WARNING: "warning.log",
        logging.ERROR: "error.log",
        logging.CRITICAL: "critical.log",
    }

    for log_level, filename in level_files.items():

        handler = logging.handlers.RotatingFileHandler(
            logs_dir / filename,
            maxBytes=5_000_000,
            backupCount=5,
            encoding="utf-8",
        )

        handler.setLevel(log_level)
        handler.addFilter(_ExactLevelFilter(log_level))
        handler.setFormatter(formatter)

        root.addHandler(handler)

    _CONFIGURED = True


def get_logger(name: str) -> logging.Logger:
    """
    Return a logger under the AutoDFIR namespace.
    """

    if not _CONFIGURED:
        configure_logging()

    return logging.getLogger(f"autodfir.{name}")