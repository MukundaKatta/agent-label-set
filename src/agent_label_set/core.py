"""Mutable string label set with set operations for LLM agent runs.

Attach and query categorical tags on agent runs, tool calls, or messages.
Supports standard set operations, prefix filtering, and fluent chaining.

Example::

    from agent_label_set import AgentLabelSet

    labels = AgentLabelSet(["tool:search", "phase:retrieval", "retry"])

    labels.add("phase:synthesis")
    labels.discard("retry")

    print(labels.has("tool:search"))           # True
    print(labels.has_all(["tool:search"]))     # True
    print(labels.with_prefix("phase:"))        # ["phase:retrieval", "phase:synthesis"]

    other = AgentLabelSet(["tool:search", "verified"])
    print(labels.intersection(other).to_list()) # ["tool:search"]
"""

from __future__ import annotations

from typing import Iterator


class AgentLabelSet:
    """Mutable set of string labels.

    All output methods return sorted lists for deterministic behaviour.

    Args:
        labels: Initial labels (duplicates ignored).
    """

    def __init__(self, labels: list[str] | None = None) -> None:
        self._labels: set[str] = set(labels) if labels else set()

    # ------------------------------------------------------------------
    # Mutations
    # ------------------------------------------------------------------

    def add(self, label: str) -> AgentLabelSet:
        """Add *label* (no-op if already present).

        Returns ``self`` for chaining.
        """
        self._labels.add(label)
        return self

    def add_all(self, labels: list[str]) -> AgentLabelSet:
        """Add multiple labels.

        Returns ``self`` for chaining.
        """
        for label in labels:
            self._labels.add(label)
        return self

    def discard(self, label: str) -> AgentLabelSet:
        """Remove *label* if present (no-op otherwise).

        Returns ``self`` for chaining.
        """
        self._labels.discard(label)
        return self

    def discard_all(self, labels: list[str]) -> AgentLabelSet:
        """Remove all matching labels.

        Returns ``self`` for chaining.
        """
        for label in labels:
            self._labels.discard(label)
        return self

    def discard_prefix(self, prefix: str) -> AgentLabelSet:
        """Remove all labels that start with *prefix*.

        Returns ``self`` for chaining.
        """
        to_remove = [lbl for lbl in self._labels if lbl.startswith(prefix)]
        for label in to_remove:
            self._labels.discard(label)
        return self

    def clear(self) -> AgentLabelSet:
        """Remove all labels.

        Returns ``self`` for chaining.
        """
        self._labels.clear()
        return self

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------

    def has(self, label: str) -> bool:
        """Return ``True`` if *label* is present."""
        return label in self._labels

    def has_any(self, labels: list[str]) -> bool:
        """Return ``True`` if at least one of *labels* is present."""
        return any(lbl in self._labels for lbl in labels)

    def has_all(self, labels: list[str]) -> bool:
        """Return ``True`` if every label in *labels* is present."""
        return all(lbl in self._labels for lbl in labels)

    def with_prefix(self, prefix: str) -> list[str]:
        """Return sorted list of labels that start with *prefix*."""
        return sorted(lbl for lbl in self._labels if lbl.startswith(prefix))

    def count(self) -> int:
        """Number of labels in the set."""
        return len(self._labels)

    def is_empty(self) -> bool:
        """``True`` if the set has no labels."""
        return len(self._labels) == 0

    # ------------------------------------------------------------------
    # Set operations (return new AgentLabelSet)
    # ------------------------------------------------------------------

    def union(self, other: AgentLabelSet) -> AgentLabelSet:
        """Return a new set containing labels from both sets."""
        return AgentLabelSet(sorted(self._labels | other._labels))

    def intersection(self, other: AgentLabelSet) -> AgentLabelSet:
        """Return a new set containing only labels present in both sets."""
        return AgentLabelSet(sorted(self._labels & other._labels))

    def difference(self, other: AgentLabelSet) -> AgentLabelSet:
        """Return a new set of labels in ``self`` but not in *other*."""
        return AgentLabelSet(sorted(self._labels - other._labels))

    def symmetric_difference(self, other: AgentLabelSet) -> AgentLabelSet:
        """Return a new set of labels in exactly one of the two sets."""
        return AgentLabelSet(sorted(self._labels ^ other._labels))

    def is_subset(self, other: AgentLabelSet) -> bool:
        """Return ``True`` if every label in ``self`` is also in *other*."""
        return self._labels.issubset(other._labels)

    def is_superset(self, other: AgentLabelSet) -> bool:
        """Return ``True`` if ``self`` contains every label in *other*."""
        return self._labels.issuperset(other._labels)

    def is_disjoint(self, other: AgentLabelSet) -> bool:
        """Return ``True`` if the two sets share no labels."""
        return self._labels.isdisjoint(other._labels)

    # ------------------------------------------------------------------
    # Export
    # ------------------------------------------------------------------

    def to_list(self) -> list[str]:
        """Return sorted list of all labels."""
        return sorted(self._labels)

    def to_set(self) -> set[str]:
        """Return a copy of the underlying set."""
        return set(self._labels)

    def copy(self) -> AgentLabelSet:
        """Return a shallow copy of this label set."""
        return AgentLabelSet(list(self._labels))

    # ------------------------------------------------------------------
    # Dunder
    # ------------------------------------------------------------------

    def __contains__(self, label: object) -> bool:
        return label in self._labels

    def __len__(self) -> int:
        return len(self._labels)

    def __iter__(self) -> Iterator[str]:
        """Iterate over labels in sorted order (deterministic)."""
        return iter(sorted(self._labels))

    def __eq__(self, other: object) -> bool:
        if isinstance(other, AgentLabelSet):
            return self._labels == other._labels
        return NotImplemented

    def __repr__(self) -> str:
        return f"AgentLabelSet({self.to_list()!r})"
