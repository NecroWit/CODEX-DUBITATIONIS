"""Storage-independent, selection and Forum publication of AKF knowledge units."""

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class KnowledgeQuery:
    record_id: str | None = None
    revision: int | None = None
    record_type: str | None = None
    contributor_aid: str | None = None
    contributor_role: str | None = None
    relation_target: str | None = None
    relation_type: str | None = None
    relation_revision: int | str | None = None


class KnowledgeRepository(Protocol):
    def find(self, query: KnowledgeQuery) -> list[str]:
        """Return matching original AKF texts, ordered by (id, revision).

        Non-None criteria are combined with AND. Contributor and relation
        criteria each apply to a single corresponding entry. An unspecified
        revision does not select the latest. Missing matches return [].
        Invalid or ambiguous stored records raise an error.
        """
        ...


class ForumRepository(KnowledgeRepository, Protocol):
    """One shared Forum scope. Reads see the last refreshed snapshot."""

    def refresh(self) -> None:
        """Make newly published records visible or report a synchronization failure."""
        ...

    def publish(self, payload: str) -> None:
        """Append one exact AKF. Identical replay is a no-op, conflicting text fails."""
        ...
