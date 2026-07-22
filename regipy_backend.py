# -----------------------------------------------------------------------------
# Regipy Backend v2 Extension
# Part 2
# -----------------------------------------------------------------------------

from functools import lru_cache


class RegipyUtilities:
    """
    Helper functions for RegipyBackend.
    """

    @staticmethod
    def key_exists(
        hive,
        key_path: str,
    ) -> bool:

        try:

            hive.get_key(
                RegipyBackend._normalize_path(
                    key_path
                )
            )

            return True

        except Exception:
            return False

    @staticmethod
    def value_exists(
        hive,
        key_path: str,
        value_name: str,
    ) -> bool:

        try:

            key = hive.get_key(
                RegipyBackend._normalize_path(
                    key_path
                )
            )

            for value in key.iter_values(as_json=False):

                if (
                    getattr(
                        value,
                        "name",
                        "",
                    ).lower()
                    ==
                    value_name.lower()
                ):
                    return True

        except Exception:
            pass

        return False


# -----------------------------------------------------------------------------
# Cached Backend
# -----------------------------------------------------------------------------


class CachedRegipyBackend(RegipyBackend):

    """
    Enterprise cache layer.
    """

    @lru_cache(maxsize=4096)
    def get_key(
        self,
        hive_handle,
        key_path: str,
    ):

        return super().get_key(
            hive_handle,
            key_path,
        )


# -----------------------------------------------------------------------------
# Registry Search
# -----------------------------------------------------------------------------


class RegipySearch:

    def __init__(
        self,
        backend: RegipyBackend,
    ):

        self.backend = backend

    def find_key(
        self,
        hive,
        keyword: str,
        start_path: str = "",
    ):

        keyword = keyword.lower()

        for key in self.backend.walk(
            hive,
            start_path,
        ):

            if keyword in key.path.lower():
                yield key

    def find_value(
        self,
        hive,
        keyword: str,
        start_path: str = "",
    ):

        keyword = keyword.lower()

        for key in self.backend.walk(
            hive,
            start_path,
        ):

            for value in key.values:

                text = (
                    f"{value.name} {value.data}"
                ).lower()

                if keyword in text:
                    yield key.path, value


# -----------------------------------------------------------------------------
# Hive Information
# -----------------------------------------------------------------------------


class HiveInformation:

    def __init__(
        self,
        backend: RegipyBackend,
    ):

        self.backend = backend

    def root_key(
        self,
        hive,
    ):

        return hive.root

    def root_name(
        self,
        hive,
    ) -> str:

        return getattr(
            hive.root,
            "name",
            "",
        )

    def total_keys(
        self,
        hive,
    ) -> int:

        total = 0

        for _ in self.backend.walk(hive):
            total += 1

        return total


# -----------------------------------------------------------------------------
# Validation
# -----------------------------------------------------------------------------


def validate_hive(
    hive_path: Path,
) -> bool:

    try:

        backend = RegipyBackend()

        backend.open_hive(
            hive_path,
        )

        return True

    except Exception:

        return False


# -----------------------------------------------------------------------------
# Factory
# -----------------------------------------------------------------------------


def create_backend():

    return CachedRegipyBackend()


# -----------------------------------------------------------------------------
# Auto Install
# -----------------------------------------------------------------------------


def install_cached():

    from core.registry_engine import set_backend

    backend = CachedRegipyBackend()

    set_backend(
        backend,
    )

    logger.info(
        "CachedRegipyBackend installed."
    )