"""
core/backends/regipy_backend.py
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from core.exceptions import RegistryHiveError, RegistryKeyNotFoundError
from core.logging_setup import get_logger
from core.registry_engine import (
    RegistryBackend,
    RegistryKeyInfo,
    RegistryValue,
    set_backend,
)

logger = get_logger("backends.regipy_backend")


def _convert_time(value: Any) -> datetime | None:
    if value is None:
        return None

    if isinstance(value, datetime):
        if value.tzinfo:
            return value.astimezone(timezone.utc).replace(tzinfo=None)
        return value

    dt = getattr(value, "datetime", None)
    if isinstance(dt, datetime):
        if dt.tzinfo:
            return dt.astimezone(timezone.utc).replace(tzinfo=None)
        return dt

    return None


class RegipyBackend(RegistryBackend):
    """
    Registry backend powered by regipy.
    """

    def __init__(self) -> None:
        try:
            import regipy  # noqa
        except ImportError as exc:
            raise RegistryHiveError(
                "regipy package is not installed. Run: pip install regipy"
            ) from exc

    def open_hive(self, hive_path: Path):

        from regipy.registry import RegistryHive
        from regipy.exceptions import RegistryParsingException

        try:
            return RegistryHive(str(hive_path))
        except RegistryParsingException as exc:
            raise RegistryHiveError(str(exc)) from exc

    @staticmethod
    def _normalize(path: str) -> str:
        path = path.strip("\\")
        if path:
            return "\\" + path
        return "\\"

    def get_key(self, hive_handle, key_path: str):

        from regipy.exceptions import RegistryKeyNotFoundException

        try:
            key = hive_handle.get_key(self._normalize(key_path))
        except RegistryKeyNotFoundException as exc:
            raise RegistryKeyNotFoundError(key_path) from exc

        return self._build_key(key, key_path)

    def walk(
        self,
        hive_handle,
        start_path: str = "",
    ) -> Iterator[RegistryKeyInfo]:

        from regipy.exceptions import RegistryKeyNotFoundException

        try:

            if start_path:
                root = hive_handle.get_key(self._normalize(start_path))
            else:
                root = hive_handle.root

        except RegistryKeyNotFoundException as exc:
            raise RegistryKeyNotFoundError(start_path) from exc

        yield self._build_key(root, start_path)

        recurse = getattr(hive_handle, "recurse_subkeys", None)

        if recurse:

            for subkey in recurse(key=root):

                if start_path:
                    path = start_path + "\\" + subkey.name
                else:
                    path = subkey.name

                yield self._build_key(subkey, path)

    @staticmethod
    def _build_key(key, path: str):

        values = []

        iterator = getattr(key, "iter_values", None)

        if iterator:
            for value in iterator(as_json=False):

                values.append(
                    RegistryValue(
                        name=getattr(value, "name", "") or "(default)",
                        value_type=str(getattr(value, "value_type", "")),
                        data=getattr(value, "value", None),
                    )
                )

        subkeys = []

        iterator = getattr(key, "iter_subkeys", None)

        if iterator:
            for child in iterator():
                subkeys.append(child.name)

        last = _convert_time(
            getattr(
                getattr(key, "header", None),
                "last_modified",
                None,
            )
        )

        return RegistryKeyInfo(
            path=path,
            last_written=last,
            values=values,
            subkey_names=subkeys,
        )


def install() -> None:
    """
    Register RegipyBackend as the active registry backend.
    """
    set_backend(RegipyBackend())
    logger.info("Regipy backend installed.")