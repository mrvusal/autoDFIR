# -------------------------------------------------------------------------
# Registry Engine v2 Extension
# Part 2
# -------------------------------------------------------------------------

import threading
from collections.abc import Iterator


class RegistryWalker:
    """
    High-level recursive walker used by parsers.

    Instead of every parser implementing its own recursive traversal,
    parsers simply call:

        walker.walk("ControlSet001\\Enum")

    or

        walker.find_keys("USBSTOR")

    """

    def __init__(self, hive: RegistryHive):
        self.hive = hive

    def walk(self, start_path: str = "") -> Iterator[RegistryKeyInfo]:
        yield from self.hive.walk(start_path)

    def find_keys(self, keyword: str, start_path: str = "") -> list[RegistryKeyInfo]:
        keyword = keyword.lower()
        matches: list[RegistryKeyInfo] = []

        for key in self.walk(start_path):
            if keyword in key.path.lower():
                matches.append(key)

        return matches

    def find_values(
        self,
        keyword: str,
        start_path: str = "",
    ) -> list[tuple[str, RegistryValue]]:

        return self.hive.search_values(keyword, start_path)


# -------------------------------------------------------------------------
# Registry Cache
# -------------------------------------------------------------------------


class RegistryCache:
    """
    Global hive cache.

    Avoids opening the same hive multiple times.

    Example

        SYSTEM
             ↓
        RegistryHive

    returned every time.
    """

    _lock = threading.Lock()
    _cache: dict[str, RegistryHive] = {}

    @classmethod
    def get(
        cls,
        hive_path: Path,
        hive_type: str,
    ) -> RegistryHive:

        key = str(hive_path.resolve())

        with cls._lock:

            if key not in cls._cache:
                cls._cache[key] = RegistryHive(
                    hive_path=hive_path,
                    hive_type=hive_type,
                )

            return cls._cache[key]

    @classmethod
    def clear(cls):

        with cls._lock:
            cls._cache.clear()

    @classmethod
    def size(cls) -> int:
        return len(cls._cache)


# -------------------------------------------------------------------------
# ControlSet Resolver
# -------------------------------------------------------------------------


class ControlSetResolver:
    """
    Automatically resolves CurrentControlSet.

    Reads:

        Select\\Current

    and returns

        ControlSet00X

    """

    def __init__(self, hive: RegistryHive):

        self.hive = hive

    def current_control_set(self) -> str:

        select = self.hive.get_key("Select")

        current = None

        for value in select.values:

            if value.name.lower() == "current":
                current = int(value.data)
                break

        if current is None:
            raise RegistryHiveError(
                "SYSTEM hive does not contain Select\\Current"
            )

        return f"ControlSet{current:03d}"

    def build_path(self, relative_path: str) -> str:

        cs = self.current_control_set()

        relative_path = relative_path.lstrip("\\")

        return f"{cs}\\{relative_path}"


# -------------------------------------------------------------------------
# Registry Search Engine
# -------------------------------------------------------------------------


class RegistrySearchEngine:

    def __init__(self, hive: RegistryHive):

        self.hive = hive
        self.walker = RegistryWalker(hive)

    def key_exists(self, path: str) -> bool:

        try:
            self.hive.get_key(path)
            return True
        except RegistryKeyNotFoundError:
            return False

    def value_exists(
        self,
        key_path: str,
        value_name: str,
    ) -> bool:

        key = self.hive.get_key(key_path)

        for value in key.values:

            if value.name.lower() == value_name.lower():
                return True

        return False

    def search_key_name(
        self,
        keyword: str,
        start_path: str = "",
    ) -> list[RegistryKeyInfo]:

        return self.walker.find_keys(
            keyword,
            start_path,
        )

    def search_value_data(
        self,
        keyword: str,
        start_path: str = "",
    ) -> list[tuple[str, RegistryValue]]:

        return self.walker.find_values(
            keyword,
            start_path,
        )


# -------------------------------------------------------------------------
# Registry Utilities
# -------------------------------------------------------------------------


def normalize_registry_path(path: str) -> str:

    path = path.replace("/", "\\")
    path = path.strip("\\")

    while "\\\\" in path:
        path = path.replace("\\\\", "\\")

    return path


def join_registry_path(*parts: str) -> str:

    clean = [
        p.strip("\\")
        for p in parts
        if p
    ]

    return "\\".join(clean)


def is_supported_hive(name: str) -> bool:

    return name.upper() in SUPPORTED_HIVES