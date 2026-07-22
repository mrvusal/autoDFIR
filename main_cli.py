"""
cli/main_cli.py
------------------
Command-line interface for AutoDFIR.

Usage:
    autodfir analyze D:\\Evidence
    autodfir analyze D:\\Evidence --html --pdf --json
    autodfir analyze D:\\Evidence --timeline
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from config import settings
from core.evidence_manager import EvidenceManager
from core.logging_setup import configure_logging, get_logger
from core.plugin_base import registry

logger = get_logger("cli")


def _install_registry_backend() -> None:
    """Wire in a real RegistryBackend if one is available, otherwise stay on NullBackend."""
    try:
        from core.backends.regipy_backend import install as install_regipy_backend

        install_regipy_backend()
    except Exception as exc:  # noqa: BLE001
        logger.warning(
            "Could not install regipy registry backend (%s). "
            "Registry parsing will raise RegistryHiveError until a backend is installed.",
            exc,
        )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="autodfir",
        description="AutoDFIR - Automated Windows Digital Forensics & Incident Response Framework",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    analyze = subparsers.add_parser("analyze", help="Analyze an evidence source")
    analyze.add_argument("evidence_path", type=Path, help="Path to the evidence folder/image")
    analyze.add_argument("--case-name", default="UNTITLED_CASE")
    analyze.add_argument("--html", action="store_true", help="Generate an HTML report")
    analyze.add_argument("--pdf", action="store_true", help="Generate a PDF report")
    analyze.add_argument("--json", action="store_true", help="Generate a JSON report")
    analyze.add_argument("--timeline", action="store_true", help="Print the merged timeline")
    analyze.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
    )

    return parser


def run_analyze(args: argparse.Namespace) -> int:
    settings.evidence_path = args.evidence_path
    settings.case_name = args.case_name
    settings.log_level = args.log_level

    configure_logging(log_level=args.log_level)

    formats = [fmt for fmt, chosen in (("html", args.html), ("pdf", args.pdf), ("json", args.json)) if chosen]
    settings.output_formats = formats or ["html", "json"]

    _install_registry_backend()

    manager = EvidenceManager()
    try:
        evidence = manager.add_evidence(args.evidence_path)
    except Exception as exc:  # noqa: BLE001
        logger.error("Failed to add evidence: %s", exc)
        return 1

    registry.discover_package("parsers.registry")
    registry.discover_package("parsers.filesystem")
    registry.discover_package("parsers.eventlogs")
    registry.discover_package("parsers.browser")

    applicable_plugins = list(registry.plugins_for(evidence))
    logger.info("Found %d applicable plugin(s) for this evidence", len(applicable_plugins))

    all_artifacts = []
    for plugin in applicable_plugins:
        try:
            artifacts = plugin.parse(evidence)
            logger.info("%s produced %d artifact(s)", plugin.name, len(artifacts))
            all_artifacts.extend(artifacts)
        except Exception as exc:  # noqa: BLE001
            logger.error("Plugin '%s' failed: %s", plugin.name, exc)

    if args.timeline:
        events = sorted(
            (event for artifact in all_artifacts for event in artifact.to_timeline_events()),
            key=lambda e: e.timestamp,
        )
        for event in events:
            print(f"{event.timestamp.isoformat()}  {event.description}")

    print(f"\nAnalysis complete. {len(all_artifacts)} artifact(s) extracted.")
    print(f"Reports requested: {', '.join(settings.output_formats)} (report generator not yet wired in this build)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "analyze":
        return run_analyze(args)

    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
