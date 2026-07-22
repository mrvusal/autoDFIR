# AutoDFIR

Automated Windows Digital Forensics & Incident Response Framework.

> **Status: Increment 1 / N** — foundational architecture only.
> This is being built incrementally, per the project's build policy
> (see "Build Policy" below). Do not expect full artifact coverage yet.

## What's in this increment

- `config.py` — central settings (case name, output dir, log level, DB path).
- `core/logging_setup.py` — rotating, per-severity logging.
- `core/exceptions.py` — domain-specific exception hierarchy.
- `core/plugin_base.py` — `ParserPlugin` abstract contract + `PluginRegistry`
  (auto-discovers parser modules under `parsers/<subpackage>/`).
- `core/registry_engine.py` — `RegistryHive` + `RegistryBackend` protocol
  (backend-agnostic; a concrete backend, e.g. `regipy`, still needs to be
  implemented and wired in via `set_backend(...)`).
- `core/evidence_manager.py` — adds evidence sources, locates hive files.
- `artifacts/base.py` — `Artifact`, `TimelineEvent`, `Evidence`, `Finding`
  base dataclasses. **All parsers return these, never raw dicts.**
- `artifacts/registry_artifacts.py` — `USBDevice`, `MountedDevice`,
  `RegistryUser`, `ExecutedProgram`, `RecentDocument`, `ShellBag`.
- `parsers/registry/usb_parser.py` — reference plugin implementation
  (USBSTOR → `USBDevice` artifacts).
- `cli/main_cli.py` + `main.py` — `analyze` subcommand wired end-to-end
  against the plugin registry.
- `tests/test_artifacts.py` — starter unit tests.

## Not yet implemented (planned increments)

- Concrete `RegistryBackend` (currently `NullBackend`, raises on use).
- Remaining registry parsers: ShellBags, UserAssist, RunMRU, Amcache,
  ShimCache, BAM, Run/RunOnce, Services, Network, MountPoints2, etc.
- Filesystem parsers: Prefetch, LNK, Jump Lists, Recycle Bin, MFT, USN
  Journal, ADS, SRUM, Windows Timeline, thumbnail/icon caches.
- Event log parsers (.evtx): Security, System, PowerShell, Sysmon, etc.
- Browser artifact parsers (Chrome/Edge/Firefox).
- Correlation Engine, Timeline Engine, Rule Engine, Risk Engine.
- AI Investigation Summary generator.
- Report Generator (HTML/PDF/JSON/CSV).
- PySide6 GUI.
- SQLite persistence layer (`database/`).

## Running what exists today

```bash
pip install -r requirements.txt

python main.py analyze /path/to/evidence --timeline --html
```

This will:
1. Register the evidence source.
2. Auto-discover parser plugins under `parsers/*`.
3. Run every plugin whose `can_handle()` returns True for that evidence.
4. Print any extracted timeline events.

Because no real `RegistryBackend` is wired in yet, hive reads will raise
`RegistryHiveError` with a clear message telling you to implement/install
one — this is intentional (fail loudly, not silently).

## Architecture

```
GUI / CLI / REST API (future)
        │
Application Layer
        │
Evidence Manager
        │
Registry Engine / Filesystem Engine / Event Log Engine
        │
Artifact Parsers (plugins)
        │
Artifact Objects (typed dataclasses)
        │
Correlation Engine → Timeline Engine → Rule Engine → Risk Engine
        │
AI Summary Engine
        │
Report Generator
```

## Build Policy

This project is built incrementally, one complete increment at a time.
Every file delivered is complete (never partial) and production-ready.
Backward compatibility is maintained between increments.
