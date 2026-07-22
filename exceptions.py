"""
core/exceptions.py
------------------
Custom exception hierarchy for AutoDFIR.
"""

from __future__ import annotations


class AutoDFIRError(Exception):
    """
    Base exception for the AutoDFIR framework.
    """

    def __init__(self, message: str = "") -> None:
        super().__init__(message)
        self.message = message

    def __str__(self) -> str:
        return self.message or self.__class__.__name__


# ---------------------------------------------------------------------
# Evidence
# ---------------------------------------------------------------------

class EvidenceError(AutoDFIRError):
    """Raised when evidence cannot be loaded."""


class EvidenceNotFoundError(EvidenceError):
    """Evidence path does not exist."""


class UnsupportedEvidenceError(EvidenceError):
    """Unsupported evidence format."""


# ---------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------

class RegistryHiveError(AutoDFIRError):
    """Registry hive loading/parsing error."""


class RegistryKeyNotFoundError(RegistryHiveError):
    """Registry key not found."""


class RegistryValueNotFoundError(RegistryHiveError):
    """Registry value not found."""


class RegistryBackendError(RegistryHiveError):
    """Registry backend failure."""


# ---------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------

class ParserError(AutoDFIRError):
    """Generic parser failure."""


class ParserConfigurationError(ParserError):
    """Parser configuration error."""


class ParserExecutionError(ParserError):
    """Parser execution failure."""


# ---------------------------------------------------------------------
# Plugin
# ---------------------------------------------------------------------

class PluginError(AutoDFIRError):
    """Plugin related error."""


class PluginRegistrationError(PluginError):
    """Plugin registration failed."""


class PluginLoadError(PluginError):
    """Plugin loading failed."""


# ---------------------------------------------------------------------
# Analyzer
# ---------------------------------------------------------------------

class AnalyzerError(AutoDFIRError):
    """Analyzer failure."""


class CorrelationError(AnalyzerError):
    """Artifact correlation error."""


# ---------------------------------------------------------------------
# Reports
# ---------------------------------------------------------------------

class ReportGenerationError(AutoDFIRError):
    """Report generation failed."""


class TimelineError(ReportGenerationError):
    """Timeline generation failed."""


# ---------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------

class DatabaseError(AutoDFIRError):
    """Database error."""


class DatabaseConnectionError(DatabaseError):
    """Database connection failed."""


class DatabaseWriteError(DatabaseError):
    """Database write failure."""


# ---------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------

class CLIError(AutoDFIRError):
    """CLI execution error."""


# ---------------------------------------------------------------------
# GUI
# ---------------------------------------------------------------------

class GUIError(AutoDFIRError):
    """GUI related error."""