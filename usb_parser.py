"""
parsers/registry/usb_parser.py
---------------------------------
Parses USB storage device history from the SYSTEM hive:

    SYSTEM\\CurrentControlSet\\Enum\\USBSTOR
    SYSTEM\\CurrentControlSet\\Enum\\USB
    SYSTEM\\MountedDevices (cross-referenced for drive letters)

This is the reference implementation demonstrating the plugin contract.
Subsequent parsers (ShellBag, UserAssist, Amcache, ShimCache, BAM, ...)
follow the same shape: implement `can_handle` + `parse`, return typed
`Artifact` subclasses, and register a module-level `PLUGIN` instance.
"""

from __future__ import annotations

import re
from pathlib import Path

from artifacts.base import Artifact, ArtifactSource, Evidence
from artifacts.registry_artifacts import USBDevice
from core.evidence_manager import EvidenceManager
from core.exceptions import ParserError
from core.logging_setup import get_logger
from core.plugin_base import ParserPlugin
from core.registry_engine import RegistryHiveError, load_hive

logger = get_logger("parsers.registry.usb_parser")

# USBSTOR device instance IDs look like:
#   Disk&Ven_Kingston&Prod_DataTraveler_3.0&Rev_PMAP\<serial>&0
_USBSTOR_DEVICE_RE = re.compile(
    r"(?P<devtype>\w+)&Ven_(?P<vendor>[^&]+)&Prod_(?P<product>[^&]+)&Rev_(?P<revision>[^\\]+)"
)


def _resolve_control_set(hive) -> str:
    """Resolve the 'CurrentControlSet' symlink to a real 'ControlSetNNN' path.

    Offline/exported SYSTEM hives don't have a live symlink for
    CurrentControlSet the way a running Windows registry does. The active
    control set is instead recorded as an integer under SYSTEM\\Select\\Current
    (e.g. 1 -> ControlSet001). Falls back to 'ControlSet001' if that value
    can't be read, since it's almost always present as at least a backup set.
    """
    try:
        select_key = hive.get_key("Select")
    except RegistryHiveError:
        logger.warning("SYSTEM\\Select key not found; defaulting to ControlSet001")
        return "ControlSet001"

    for value in select_key.values:
        if value.name == "Current":
            try:
                resolved = f"ControlSet{int(value.data):03d}"
                logger.debug("Resolved CurrentControlSet -> %s (Select\\Current=%r)", resolved, value.data)
                return resolved
            except (TypeError, ValueError):
                break

    logger.warning("SYSTEM\\Select\\Current not readable; defaulting to ControlSet001")
    return "ControlSet001"


class USBRegistryParser(ParserPlugin):
    """Extracts `USBDevice` artifacts from the SYSTEM hive's USBSTOR key."""

    name = "USB Registry Parser"
    source = ArtifactSource.REGISTRY

    def can_handle(self, evidence: Evidence) -> bool:
        manager = EvidenceManager()
        manager.evidence_items.append(evidence)
        located = manager.locate_hives(evidence)
        return any(hive.hive_type == "SYSTEM" for hive in located)

    def parse(self, evidence: Evidence) -> list[Artifact]:
        manager = EvidenceManager()
        manager.evidence_items.append(evidence)
        located = manager.locate_hives(evidence)

        system_hives = [h for h in located if h.hive_type == "SYSTEM"]
        if not system_hives:
            raise ParserError("No SYSTEM hive found for evidence; USB parsing skipped.")

        devices: list[Artifact] = []
        for hive_info in system_hives:
            try:
                hive = load_hive(hive_info.path, "SYSTEM")
            except RegistryHiveError as exc:
                logger.error("Could not open SYSTEM hive %s: %s", hive_info.path, exc)
                continue

            control_set = _resolve_control_set(hive)
            usbstor_key_path = f"{control_set}\\Enum\\USBSTOR"

            try:
                usbstor_key = hive.get_key(usbstor_key_path)
            except RegistryHiveError as exc:
                logger.warning("USBSTOR key not present in %s: %s", hive_info.path, exc)
                continue

            for device_class_name in usbstor_key.subkey_names:
                match = _USBSTOR_DEVICE_RE.search(device_class_name)
                if not match:
                    logger.debug("Skipping unrecognized USBSTOR subkey: %s", device_class_name)
                    continue

                instance_key_path = f"{usbstor_key_path}\\{device_class_name}"
                try:
                    instance_key = hive.get_key(instance_key_path)
                except RegistryHiveError:
                    continue

                for serial_key_name in instance_key.subkey_names:
                    friendly_name = self._read_string_value(
                        hive, f"{instance_key_path}\\{serial_key_name}", "FriendlyName"
                    )
                    device = USBDevice(
                        evidence_id=evidence.evidence_id,
                        source_path=str(hive_info.path),
                        vendor=match.group("vendor").replace("_", " "),
                        product=match.group("product").replace("_", " "),
                        revision=match.group("revision"),
                        serial_number=serial_key_name,
                        friendly_name=friendly_name or "",
                    )
                    devices.append(device)

        logger.info("USB parser extracted %d device(s)", len(devices))
        return devices

    @staticmethod
    def _read_string_value(hive, key_path: str, value_name: str) -> str | None:
        try:
            key_info = hive.get_key(key_path)
        except RegistryHiveError:
            return None
        for value in key_info.values:
            if value.name == value_name:
                return str(value.data)
        return None


# Module-level instance picked up automatically by PluginRegistry.discover_package
PLUGIN = USBRegistryParser()
