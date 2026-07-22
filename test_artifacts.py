"""
tests/test_artifacts.py
--------------------------
Starter unit tests covering the artifact base classes and plugin registry.
More tests will be added alongside each new parser increment.
"""

from __future__ import annotations

from datetime import datetime

import pytest

from artifacts.base import ArtifactCategory, ArtifactSource, Evidence
from artifacts.registry_artifacts import ExecutedProgram, USBDevice
from core.exceptions import PluginError
from core.plugin_base import ParserPlugin, PluginRegistry


def test_usb_device_defaults():
    device = USBDevice(evidence_id="ev-1", source_path="SYSTEM")
    assert device.source == ArtifactSource.REGISTRY
    assert device.category == ArtifactCategory.USB_DEVICE
    assert device.artifact_id  # auto-generated, non-empty


def test_usb_device_timeline_events():
    connected = datetime(2026, 1, 1, 12, 0, 0)
    removed = datetime(2026, 1, 1, 12, 4, 0)
    device = USBDevice(
        evidence_id="ev-1",
        source_path="SYSTEM",
        friendly_name="Kingston DataTraveler",
        last_connected=connected,
        last_removed=removed,
        drive_letter="E:",
    )
    events = device.to_timeline_events()
    assert len(events) == 2
    assert events[0].timestamp == connected
    assert "connected" in events[0].description.lower()
    assert events[1].timestamp == removed


def test_executed_program_timeline_event():
    ran_at = datetime(2026, 1, 1, 12, 2, 0)
    program = ExecutedProgram(
        evidence_id="ev-1",
        source_path="NTUSER.DAT",
        program_name="WINWORD.EXE",
        last_executed=ran_at,
        user="jdoe",
    )
    events = program.to_timeline_events()
    assert len(events) == 1
    assert events[0].user == "jdoe"
    assert events[0].program == "WINWORD.EXE"


class _DummyPlugin(ParserPlugin):
    name = "Dummy"
    source = ArtifactSource.REGISTRY

    def can_handle(self, evidence: Evidence) -> bool:
        return True

    def parse(self, evidence: Evidence):
        return []


def test_plugin_registry_register_and_unregister():
    reg = PluginRegistry()
    plugin = _DummyPlugin()
    reg.register(plugin)

    assert plugin in reg.all()
    assert plugin in reg.enabled_plugins()

    reg.unregister("Dummy")
    assert reg.all() == []


def test_plugin_registry_unregister_missing_raises():
    reg = PluginRegistry()
    with pytest.raises(PluginError):
        reg.unregister("DoesNotExist")


def test_plugins_for_evidence_filters_by_can_handle():
    reg = PluginRegistry()
    reg.register(_DummyPlugin())
    evidence = Evidence(display_name="test", root_path="/tmp")

    matched = list(reg.plugins_for(evidence))
    assert len(matched) == 1
