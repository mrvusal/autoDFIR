"""
artifacts/base.py
-----------------
Base artifact models used throughout AutoDFIR.
Every parser MUST return typed Artifact objects instead of dictionaries.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any


class ArtifactSource(Enum):
    """Source category of an artifact."""

    REGISTRY = "Registry"
    FILESYSTEM = "Filesystem"
    EVENTLOG = "Event Log"
    PREFETCH = "Prefetch"
    BROWSER = "Browser"
    MEMORY = "Memory"
    NETWORK = "Network"
    USN = "USN Journal"
    MFT = "MFT"
    OTHER = "Other"


class Severity(Enum):
    """Finding severity."""

    INFO = "INFO"
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


@dataclass(slots=True)
class Evidence:
    """
    Represents one evidence source.

    Example:
        Mounted image
        Triage folder
        Offline Windows installation
    """

    display_name: str
    root_path: str
    description: str = ""

    def path(self) -> Path:
        return Path(self.root_path)


@dataclass(slots=True)
class Artifact:
    """
    Base class for every forensic artifact.
    """

    artifact_type: str
    source: ArtifactSource

    timestamp: datetime | None = None

    evidence_path: str = ""

    registry_path: str = ""

    description: str = ""

    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "artifact_type": self.artifact_type,
            "source": self.source.value,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "evidence_path": self.evidence_path,
            "registry_path": self.registry_path,
            "description": self.description,
            "metadata": self.metadata,
        }


@dataclass(slots=True)
class TimelineEvent:
    """
    One event inside the generated timeline.
    """

    timestamp: datetime

    title: str

    source: str

    description: str

    artifact: Artifact

    def to_dict(self) -> dict[str, Any]:
        return {
            "timestamp": self.timestamp.isoformat(),
            "title": self.title,
            "source": self.source,
            "description": self.description,
        }


@dataclass(slots=True)
class EvidenceItem:
    """
    Individual evidence object discovered during parsing.
    """

    name: str

    location: str

    value: Any

    description: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "location": self.location,
            "value": self.value,
            "description": self.description,
        }


@dataclass(slots=True)
class Finding:
    """
    Analysis finding produced by analyzers.
    """

    title: str

    severity: Severity

    description: str

    artifacts: list[Artifact] = field(default_factory=list)

    evidence: list[EvidenceItem] = field(default_factory=list)

    recommendation: str = ""

    def add_artifact(self, artifact: Artifact) -> None:
        self.artifacts.append(artifact)

    def add_evidence(self, item: EvidenceItem) -> None:
        self.evidence.append(item)

    def to_dict(self) -> dict[str, Any]:
        return {
            "title": self.title,
            "severity": self.severity.value,
            "description": self.description,
            "recommendation": self.recommendation,
            "artifacts": [a.to_dict() for a in self.artifacts],
            "evidence": [e.to_dict() for e in self.evidence],
        }