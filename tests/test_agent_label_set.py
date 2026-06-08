"""Tests for agent_label_set (pytest style)."""

from __future__ import annotations

import os
import sys

try:
    import agent_label_set  # noqa: F401
except ModuleNotFoundError:  # pragma: no cover - only on uninstalled checkouts
    _SRC = os.path.join(os.path.dirname(os.path.dirname(__file__)), "src")
    if _SRC not in sys.path:
        sys.path.insert(0, _SRC)

from agent_label_set import AgentLabelSet

# ---------------------------------------------------------------------------
# Constructor
# ---------------------------------------------------------------------------


def test_empty_constructor():
    s = AgentLabelSet()
    assert s.count() == 0


def test_constructor_with_labels():
    s = AgentLabelSet(["a", "b", "c"])
    assert s.count() == 3


def test_constructor_deduplicates():
    s = AgentLabelSet(["x", "x", "x"])
    assert s.count() == 1


# ---------------------------------------------------------------------------
# add / add_all
# ---------------------------------------------------------------------------


def test_add_new():
    s = AgentLabelSet()
    s.add("tag")
    assert s.has("tag")


def test_add_returns_self():
    s = AgentLabelSet()
    assert s.add("t") is s


def test_add_duplicate_noop():
    s = AgentLabelSet(["a"])
    s.add("a")
    assert s.count() == 1


def test_add_all():
    s = AgentLabelSet()
    s.add_all(["a", "b", "c"])
    assert s.count() == 3


def test_add_all_returns_self():
    s = AgentLabelSet()
    assert s.add_all([]) is s


# ---------------------------------------------------------------------------
# discard / discard_all / discard_prefix
# ---------------------------------------------------------------------------


def test_discard_existing():
    s = AgentLabelSet(["a", "b"])
    s.discard("a")
    assert not s.has("a")
    assert s.has("b")


def test_discard_missing_noop():
    s = AgentLabelSet()
    s.discard("nope")  # no raise


def test_discard_returns_self():
    s = AgentLabelSet()
    assert s.discard("x") is s


def test_discard_all():
    s = AgentLabelSet(["a", "b", "c"])
    s.discard_all(["a", "c"])
    assert s.to_list() == ["b"]


def test_discard_all_returns_self():
    s = AgentLabelSet()
    assert s.discard_all([]) is s


def test_discard_prefix():
    s = AgentLabelSet(["phase:a", "phase:b", "tool:x"])
    s.discard_prefix("phase:")
    assert s.to_list() == ["tool:x"]


def test_discard_prefix_returns_self():
    s = AgentLabelSet()
    assert s.discard_prefix("x:") is s


def test_discard_prefix_no_match():
    s = AgentLabelSet(["a", "b"])
    s.discard_prefix("z:")
    assert s.count() == 2


# ---------------------------------------------------------------------------
# clear
# ---------------------------------------------------------------------------


def test_clear():
    s = AgentLabelSet(["a", "b"])
    s.clear()
    assert s.count() == 0


def test_clear_returns_self():
    s = AgentLabelSet()
    assert s.clear() is s


# ---------------------------------------------------------------------------
# has / has_any / has_all
# ---------------------------------------------------------------------------


def test_has_true():
    s = AgentLabelSet(["x"])
    assert s.has("x") is True


def test_has_false():
    s = AgentLabelSet()
    assert s.has("x") is False


def test_has_any_true():
    s = AgentLabelSet(["a", "b"])
    assert s.has_any(["b", "c"]) is True


def test_has_any_false():
    s = AgentLabelSet(["a"])
    assert s.has_any(["x", "y"]) is False


def test_has_all_true():
    s = AgentLabelSet(["a", "b", "c"])
    assert s.has_all(["a", "b"]) is True


def test_has_all_false():
    s = AgentLabelSet(["a", "b"])
    assert s.has_all(["a", "z"]) is False


def test_has_all_empty():
    s = AgentLabelSet()
    assert s.has_all([]) is True  # vacuously true


# ---------------------------------------------------------------------------
# with_prefix
# ---------------------------------------------------------------------------


def test_with_prefix():
    s = AgentLabelSet(["phase:a", "phase:b", "tool:x"])
    result = s.with_prefix("phase:")
    assert result == ["phase:a", "phase:b"]


def test_with_prefix_sorted():
    s = AgentLabelSet(["p:z", "p:a", "p:m"])
    assert s.with_prefix("p:") == ["p:a", "p:m", "p:z"]


def test_with_prefix_no_match():
    s = AgentLabelSet(["a", "b"])
    assert s.with_prefix("x:") == []


# ---------------------------------------------------------------------------
# count / is_empty
# ---------------------------------------------------------------------------


def test_count():
    s = AgentLabelSet(["a", "b"])
    assert s.count() == 2


def test_is_empty_true():
    assert AgentLabelSet().is_empty() is True


def test_is_empty_false():
    assert AgentLabelSet(["a"]).is_empty() is False


# ---------------------------------------------------------------------------
# Set operations
# ---------------------------------------------------------------------------


def test_union():
    a = AgentLabelSet(["a", "b"])
    b = AgentLabelSet(["b", "c"])
    result = a.union(b)
    assert result.to_list() == ["a", "b", "c"]


def test_intersection():
    a = AgentLabelSet(["a", "b", "c"])
    b = AgentLabelSet(["b", "c", "d"])
    result = a.intersection(b)
    assert result.to_list() == ["b", "c"]


def test_difference():
    a = AgentLabelSet(["a", "b", "c"])
    b = AgentLabelSet(["b", "c"])
    result = a.difference(b)
    assert result.to_list() == ["a"]


def test_symmetric_difference():
    a = AgentLabelSet(["a", "b"])
    b = AgentLabelSet(["b", "c"])
    result = a.symmetric_difference(b)
    assert result.to_list() == ["a", "c"]


def test_is_subset_true():
    a = AgentLabelSet(["a", "b"])
    b = AgentLabelSet(["a", "b", "c"])
    assert a.is_subset(b) is True


def test_is_subset_false():
    a = AgentLabelSet(["a", "x"])
    b = AgentLabelSet(["a", "b"])
    assert a.is_subset(b) is False


def test_is_superset_true():
    a = AgentLabelSet(["a", "b", "c"])
    b = AgentLabelSet(["a", "b"])
    assert a.is_superset(b) is True


def test_is_superset_false():
    a = AgentLabelSet(["a"])
    b = AgentLabelSet(["a", "b"])
    assert a.is_superset(b) is False


def test_is_disjoint_true():
    a = AgentLabelSet(["a", "b"])
    b = AgentLabelSet(["c", "d"])
    assert a.is_disjoint(b) is True


def test_is_disjoint_false():
    a = AgentLabelSet(["a", "b"])
    b = AgentLabelSet(["b", "c"])
    assert a.is_disjoint(b) is False


def test_set_ops_do_not_mutate():
    a = AgentLabelSet(["a", "b"])
    b = AgentLabelSet(["b", "c"])
    _ = a.union(b)
    assert a.to_list() == ["a", "b"]


# ---------------------------------------------------------------------------
# to_list / to_set / copy
# ---------------------------------------------------------------------------


def test_to_list_sorted():
    s = AgentLabelSet(["z", "a", "m"])
    assert s.to_list() == ["a", "m", "z"]


def test_to_set():
    s = AgentLabelSet(["a", "b"])
    assert s.to_set() == {"a", "b"}


def test_to_set_independent():
    s = AgentLabelSet(["a"])
    ts = s.to_set()
    ts.add("b")
    assert not s.has("b")


def test_copy():
    s = AgentLabelSet(["a", "b"])
    c = s.copy()
    c.add("c")
    assert not s.has("c")


# ---------------------------------------------------------------------------
# Dunder
# ---------------------------------------------------------------------------


def test_contains():
    s = AgentLabelSet(["x"])
    assert "x" in s


def test_not_contains():
    s = AgentLabelSet()
    assert "x" not in s


def test_len():
    s = AgentLabelSet(["a", "b", "c"])
    assert len(s) == 3


def test_iter_sorted():
    s = AgentLabelSet(["z", "a", "m"])
    assert list(s) == ["a", "m", "z"]


def test_eq_true():
    a = AgentLabelSet(["a", "b"])
    b = AgentLabelSet(["b", "a"])
    assert a == b


def test_eq_false():
    a = AgentLabelSet(["a"])
    b = AgentLabelSet(["b"])
    assert a != b


def test_repr():
    s = AgentLabelSet(["b", "a"])
    r = repr(s)
    assert "['a', 'b']" in r


# ---------------------------------------------------------------------------
# Chaining
# ---------------------------------------------------------------------------


def test_chaining():
    s = (
        AgentLabelSet()
        .add("a")
        .add_all(["b", "c"])
        .discard("b")
        .discard_all(["c"])
    )
    assert s.to_list() == ["a"]
