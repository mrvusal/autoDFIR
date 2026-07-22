"""
artifacts/registry_artifacts.py
--------------------------------
Typed Registry artifacts used throughout AutoDFIR.
"""

from __future__ import annotations

from dataclasses import dataclass

from artifacts.base import Artifact, ArtifactSource


@dataclass(slots=True)
class USBDevice(Artifact):
    vendor: str = ""
    product: str = ""
    serial_number: str = ""
    device_class: str = ""
    first_connected = None
    last_connected = None

    def __post_init__(self):
        self.artifact_type = "USB Device"
        self.source = ArtifactSource.REGISTRY


@dataclass(slots=True)
class MountedDevice(Artifact):
    device_name: str = ""
    volume_guid: str = ""
    drive_letter: str = ""

    def __post_init__(self):
        self.artifact_type = "Mounted Device"
        self.source = ArtifactSource.REGISTRY


@dataclass(slots=True)
class RegistryUser(Artifact):
    username: str = ""
    sid: str = ""
    profile_path: str = ""

    def __post_init__(self):
        self.artifact_type = "Registry User"
        self.source = ArtifactSource.REGISTRY


@dataclass(slots=True)
class ExecutedProgram(Artifact):
    program_name: str = ""
    executable_path: str = ""
    run_count: int = 0
    last_run_time = None

    def __post_init__(self):
        self.artifact_type = "Executed Program"
        self.source = ArtifactSource.REGISTRY


@dataclass(slots=True)
class RecentDocument(Artifact):
    file_name: str = ""
    file_path: str = ""
    extension: str = ""

    def __post_init__(self):
        self.artifact_type = "Recent Document"
        self.source = ArtifactSource.REGISTRY


@dataclass(slots=True)
class ShellBag(Artifact):
    folder_name: str = ""
    folder_path: str = ""
    shell_type: str = ""
    last_accessed = None

    def __post_init__(self):
        self.artifact_type = "ShellBag"
        self.source = ArtifactSource.REGISTRY