"""
core/plugin_base.py
-------------------
Plugin architecture for AutoDFIR.
"""

from __future__ import annotations

import abc
import importlib
import pkgutil
from types import ModuleType
from typing import Iterable

from artifacts.base import Artifact, ArtifactSource, Evidence
from core.exceptions import (
    PluginError,
    PluginLoadError,
    PluginRegistrationError,
)
from core.logging_setup import get_logger

logger = get_logger("plugin_base")


class ParserPlugin(abc.ABC):
    """
    Base class for every parser plugin.
    """

    name: str = "Unnamed Plugin"

    source: ArtifactSource = ArtifactSource.OTHER

    version: str = "1.0"

    author: str = "AutoDFIR"

    enabled: bool = True

    priority: int = 100

    @abc.abstractmethod
    def can_handle(self, evidence: Evidence) -> bool:
        """
        Return True if this parser supports the evidence.
        """

    @abc.abstractmethod
    def parse(self, evidence: Evidence) -> list[Artifact]:
        """
        Parse evidence and return Artifact objects.
        """

    def initialize(self) -> None:
        """
        Optional initialization.
        """

    def shutdown(self) -> None:
        """
        Optional cleanup.
        """

    def __repr__(self) -> str:
        return (
            f"<{self.__class__.__name__} "
            f"name={self.name!r} "
            f"enabled={self.enabled}>"
        )


class PluginRegistry:
    """
    Holds every parser plugin.
    """

    def __init__(self):
        self._plugins: list[ParserPlugin] = []

    def register(self, plugin: ParserPlugin) -> None:

        if not isinstance(plugin, ParserPlugin):
            raise PluginRegistrationError(
                f"{plugin} is not a ParserPlugin."
            )

        logger.info("Registering plugin: %s", plugin.name)

        self._plugins.append(plugin)

        self._plugins.sort(key=lambda x: x.priority)

    def unregister(self, plugin_name: str):

        before = len(self._plugins)

        self._plugins = [
            p for p in self._plugins
            if p.name != plugin_name
        ]

        if before == len(self._plugins):
            raise PluginRegistrationError(
                f"Plugin '{plugin_name}' not found."
            )

    def all(self) -> list[ParserPlugin]:
        return list(self._plugins)

    def enabled_plugins(self) -> list[ParserPlugin]:
        return [
            p
            for p in self._plugins
            if p.enabled
        ]

    def discover_package(self, package_name: str):

        try:
            package: ModuleType = importlib.import_module(
                package_name
            )

        except ImportError as exc:
            raise PluginLoadError(str(exc)) from exc

        if not hasattr(package, "__path__"):
            raise PluginError(
                f"{package_name} is not a package."
            )

        for _, module_name, _ in pkgutil.iter_modules(
            package.__path__
        ):

            full_name = f"{package_name}.{module_name}"

            try:
                module = importlib.import_module(full_name)

            except Exception as exc:
                logger.exception(
                    "Cannot import plugin: %s",
                    full_name,
                )
                continue

            plugin = getattr(module, "PLUGIN", None)

            if isinstance(plugin, ParserPlugin):
                self.register(plugin)

    def plugins_for(
        self,
        evidence: Evidence,
    ) -> Iterable[ParserPlugin]:

        for plugin in self.enabled_plugins():

            try:
                if plugin.can_handle(evidence):
                    yield plugin

            except Exception:

                logger.exception(
                    "Plugin '%s' failed during can_handle().",
                    plugin.name,
                )

    def clear(self):

        self._plugins.clear()

    def count(self) -> int:
        return len(self._plugins)


registry = PluginRegistry()