# -----------------------------------------------------------------------------
# Evidence Manager v2 Extension
# Part 2
# -----------------------------------------------------------------------------

from collections import defaultdict


@dataclass
class EvidenceStatistics:

    total_hives: int = 0
    system_hives: int = 0
    user_hives: int = 0
    users: int = 0


class EvidenceDatabase:
    """
    Keeps every discovered evidence object in memory.

    Future:
        SQLite backend.
    """

    def __init__(self):

        self._items: dict[str, Evidence] = {}

    def add(self, evidence: Evidence):

        self._items[evidence.display_name] = evidence

    def get(self, name: str) -> Evidence:

        return self._items[name]

    def all(self) -> list[Evidence]:

        return list(self._items.values())

    def count(self) -> int:

        return len(self._items)

    def clear(self):

        self._items.clear()


class HiveIndex:

    """
    Fast hive lookup.
    """

    def __init__(self):

        self._index: dict[str, list[LocatedHive]] = defaultdict(list)

    def build(
        self,
        hives: list[LocatedHive],
    ):

        self._index.clear()

        for hive in hives:

            self._index[hive.hive_type].append(hive)

    def get(
        self,
        hive_type: str,
    ) -> list[LocatedHive]:

        return self._index.get(
            hive_type,
            [],
        )

    def exists(
        self,
        hive_type: str,
    ) -> bool:

        return hive_type in self._index


class EvidenceAnalyzer:

    """
    High-level evidence inspection.
    """

    def __init__(
        self,
        manager: EvidenceManager,
    ):

        self.manager = manager

    def statistics(
        self,
        evidence: Evidence,
    ) -> EvidenceStatistics:

        stats = EvidenceStatistics()

        hives = self.manager.locate_hives(
            evidence,
        )

        stats.total_hives = len(hives)

        users = set()

        for hive in hives:

            if hive.owner_user:
                stats.user_hives += 1
                users.add(hive.owner_user)
            else:
                stats.system_hives += 1

        stats.users = len(users)

        return stats

    def validate(
        self,
        evidence: Evidence,
    ) -> bool:

        root = Path(
            evidence.root_path,
        )

        return root.exists()


# -----------------------------------------------------------------------------
# Helpers
# -----------------------------------------------------------------------------


database = EvidenceDatabase()


def register_evidence(
    manager: EvidenceManager,
    root: Path,
):

    evidence = manager.add_evidence(root)

    database.add(evidence)

    return evidence


def list_evidence() -> list[Evidence]:

    return database.all()


def evidence_count() -> int:

    return database.count()