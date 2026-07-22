"""
config.py
---------
Global configuration for AutoDFIR.

All application paths and default settings are defined here.
"""

from pathlib import Path

# ----------------------------------------------------------------------
# Project Root
# ----------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent

# ----------------------------------------------------------------------
# Directories
# ----------------------------------------------------------------------

ARTIFACTS_DIR = PROJECT_ROOT / "artifacts"
CORE_DIR = PROJECT_ROOT / "core"
PARSERS_DIR = PROJECT_ROOT / "parsers"
ANALYZERS_DIR = PROJECT_ROOT / "analyzers"
REPORTS_DIR = PROJECT_ROOT / "reports"
DATABASE_DIR = PROJECT_ROOT / "database"
GUI_DIR = PROJECT_ROOT / "gui"
CLI_DIR = PROJECT_ROOT / "cli"
TESTS_DIR = PROJECT_ROOT / "tests"
LOGS_DIR = PROJECT_ROOT / "logs"
OUTPUT_DIR = PROJECT_ROOT / "output"
TEMP_DIR = PROJECT_ROOT / "temp"

# ----------------------------------------------------------------------
# Create required folders automatically
# ----------------------------------------------------------------------

_REQUIRED_DIRS = [
    ARTIFACTS_DIR,
    CORE_DIR,
    PARSERS_DIR,
    ANALYZERS_DIR,
    REPORTS_DIR,
    DATABASE_DIR,
    GUI_DIR,
    CLI_DIR,
    TESTS_DIR,
    LOGS_DIR,
    OUTPUT_DIR,
    TEMP_DIR,
]

for directory in _REQUIRED_DIRS:
    directory.mkdir(parents=True, exist_ok=True)

# ----------------------------------------------------------------------
# Logging
# ----------------------------------------------------------------------

DEFAULT_LOG_LEVEL = "INFO"

# ----------------------------------------------------------------------
# Database
# ----------------------------------------------------------------------

DATABASE_FILE = DATABASE_DIR / "autodfir.db"

# ----------------------------------------------------------------------
# Reports
# ----------------------------------------------------------------------

DEFAULT_REPORT_NAME = "report.html"
DEFAULT_TIMELINE_NAME = "timeline.csv"

# ----------------------------------------------------------------------
# Registry
# ----------------------------------------------------------------------

SUPPORTED_HIVES = (
    "SYSTEM",
    "SOFTWARE",
    "SAM",
    "SECURITY",
    "DEFAULT",
    "NTUSER.DAT",
    "USRCLASS.DAT",
)

# ----------------------------------------------------------------------
# Performance
# ----------------------------------------------------------------------

REGISTRY_CACHE_SIZE = 2048

MAX_WORKERS = 4

# ----------------------------------------------------------------------
# Application
# ----------------------------------------------------------------------

APP_NAME = "AutoDFIR"

APP_VERSION = "1.0.0"

AUTHOR = "Revan"

DESCRIPTION = (
    "AutoDFIR - Automated Digital Forensics and Incident Response Framework"
)