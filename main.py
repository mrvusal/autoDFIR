"""
main.py
-------
AutoDFIR entry point.

Without arguments, launches the GUI (once implemented in gui/). With
arguments, delegates to the CLI. This mirrors the architecture diagram
where GUI and CLI both sit on top of the same Application Layer.
"""

from __future__ import annotations

import sys

from config import APP_NAME, APP_VERSION
from core.logging_setup import configure_logging, get_logger

logger = get_logger("main")


def main() -> int:
    configure_logging()
    logger.info("%s v%s starting", APP_NAME, APP_VERSION)

    if len(sys.argv) > 1:
        from cli.main_cli import main as cli_main

        return cli_main(sys.argv[1:])

    print(f"{APP_NAME} v{APP_VERSION}")
    print("No GUI implementation is wired in yet for this build.")
    print("Use the CLI instead, e.g.:")
    print("  python main.py analyze /path/to/evidence --html --timeline")
    return 0


if __name__ == "__main__":
    sys.exit(main())
