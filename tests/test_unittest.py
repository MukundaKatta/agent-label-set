"""Standard-library ``unittest`` suite for :mod:`agent_label_set`.

These tests intentionally depend only on the Python standard library so the
package can be exercised on a fresh checkout without installing any third-party
test runner::

    python3 -m unittest discover -s tests

The pytest-style tests in ``test_agent_label_set.py`` cover the same ground for
contributors who prefer pytest; this module mirrors and extends that coverage
with a few additional edge cases (chaining, idempotency of set operations,
prefix handling, equality semantics).
"""

from __future__ import annotations

import os
import sys
import unittest

# Allow running directly from a src-layout checkout without an editable
# install: put ``<repo>/src`` on the import path if the package is not already
# importable.
try:  # pragma: no cover - exercised implicitly by the import below
    import agent_label_set  # noqa: F401
except ModuleNotFoundError:  # pragma: no cover - only on uninstalled checkouts
    _SRC = os.path.join(os.path.dirname(os.path.dirname(__file__)), "src")
    if _SRC not in sys.path:
        sys.path.insert(0, _SRC)

from agent_label_set import AgentLabelSet, __version__


class ConstructorTests(unittest.TestCase):
    def test_empty(self) -> None:
        self.assertEqual(AgentLabelSet().count(), 0)
        self.assertTrue(AgentLabelSet().is_empty())

    def test_none_is_empty(self) -> None:
        self.assertEqual(AgentLabelSet(None).count(), 0)

    def test_with_labels(self) -> None:
        self.assertEqual(AgentLabelSet(["a", "b", "c"]).count(), 3)

    def test_deduplicates(self) -> None:
        self.assertEqual(AgentLabelSet(["x", "x", "x"]).count(), 1)

    def test_constructor_does_not_alias_input(self) -> None:
        source = ["a", "b"]
        s = AgentLabelSet(source)
        source.append("c")
        self.assertFalse(s.has("c"))


class MutationTests(unittest.TestCase):
    def test_add_and_has(self) -> None:
        s = AgentLabelSet()
        self.assertIs(s.add("tag"), s)
        self.assertTrue(s.has("tag"))

    def test_add_duplicate_noop(self) -> None:
        s = AgentLabelSet(["a"])
        s.add("a")
        self.assertEqual(s.count(), 1)

    def test_add_all(self) -> None:
        s = AgentLabelSet()
        self.assertIs(s.add_all(["a", "b", "c"]), s)
        self.assertEqual(s.to_list(), ["a", "b", "c"])

    def test_discard(self) -> None:
        s = AgentLabelSet(["a", "b"])
        self.assertIs(s.discard("a"), s)
        self.assertEqual(s.to_list(), ["b"])

    def test_discard_missing_is_noop(self) -> None:
        s = AgentLabelSet(["a"])
        s.discard("missing")  # must not raise
        self.assertEqual(s.to_list(), ["a"])

    def test_discard_all(self) -> None:
        s = AgentLabelSet(["a", "b", "c"])
        self.assertIs(s.discard_all(["a", "c"]), s)
        self.assertEqual(s.to_list(), ["b"])

    def test_discard_prefix(self) -> None:
        s = AgentLabelSet(["phase:a", "phase:b", "tool:x"])
        self.assertIs(s.discard_prefix("phase:"), s)
        self.assertEqual(s.to_list(), ["tool:x"])

    def test_discard_prefix_no_match(self) -> None:
        s = AgentLabelSet(["a", "b"])
        s.discard_prefix("z:")
        self.assertEqual(s.count(), 2)

    def test_discard_empty_prefix_removes_everything(self) -> None:
        # Every string starts with "", so an empty prefix clears the set.
        s = AgentLabelSet(["a", "b", "c"])
        s.discard_prefix("")
        self.assertTrue(s.is_empty())

    def test_clear(self) -> None:
        s = AgentLabelSet(["a", "b"])
        self.assertIs(s.clear(), s)
        self.assertTrue(s.is_empty())


class QueryTests(unittest.TestCase):
    def test_has(self) -> None:
        s = AgentLabelSet(["x"])
        self.assertTrue(s.has("x"))
        self.assertFalse(s.has("y"))

    def test_has_any(self) -> None:
        s = AgentLabelSet(["a", "b"])
        self.assertTrue(s.has_any(["b", "c"]))
        self.assertFalse(s.has_any(["x", "y"]))

    def test_has_any_empty_is_false(self) -> None:
        self.assertFalse(AgentLabelSet(["a"]).has_any([]))

    def test_has_all(self) -> None:
        s = AgentLabelSet(["a", "b", "c"])
        self.assertTrue(s.has_all(["a", "b"]))
        self.assertFalse(s.has_all(["a", "z"]))

    def test_has_all_empty_is_vacuously_true(self) -> None:
        self.assertTrue(AgentLabelSet().has_all([]))

    def test_with_prefix_is_sorted(self) -> None:
        s = AgentLabelSet(["p:z", "p:a", "p:m", "other"])
        self.assertEqual(s.with_prefix("p:"), ["p:a", "p:m", "p:z"])

    def test_with_prefix_no_match(self) -> None:
        self.assertEqual(AgentLabelSet(["a"]).with_prefix("z:"), [])

    def test_count_and_len_agree(self) -> None:
        s = AgentLabelSet(["a", "b", "c"])
        self.assertEqual(s.count(), len(s))


class SetOperationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.a = AgentLabelSet(["a", "b", "c"])
        self.b = AgentLabelSet(["b", "c", "d"])

    def test_union(self) -> None:
        self.assertEqual(self.a.union(self.b).to_list(), ["a", "b", "c", "d"])

    def test_intersection(self) -> None:
        self.assertEqual(self.a.intersection(self.b).to_list(), ["b", "c"])

    def test_difference(self) -> None:
        self.assertEqual(self.a.difference(self.b).to_list(), ["a"])

    def test_symmetric_difference(self) -> None:
        self.assertEqual(
            self.a.symmetric_difference(self.b).to_list(), ["a", "d"]
        )

    def test_set_ops_return_new_instances(self) -> None:
        result = self.a.union(self.b)
        self.assertIsInstance(result, AgentLabelSet)
        self.assertIsNot(result, self.a)

    def test_set_ops_do_not_mutate_operands(self) -> None:
        self.a.union(self.b)
        self.a.intersection(self.b)
        self.a.difference(self.b)
        self.a.symmetric_difference(self.b)
        self.assertEqual(self.a.to_list(), ["a", "b", "c"])
        self.assertEqual(self.b.to_list(), ["b", "c", "d"])

    def test_subset_superset_disjoint(self) -> None:
        small = AgentLabelSet(["a", "b"])
        big = AgentLabelSet(["a", "b", "c"])
        self.assertTrue(small.is_subset(big))
        self.assertTrue(big.is_superset(small))
        self.assertFalse(small.is_disjoint(big))
        self.assertTrue(small.is_disjoint(AgentLabelSet(["x", "y"])))


class ExportAndDunderTests(unittest.TestCase):
    def test_to_list_sorted(self) -> None:
        self.assertEqual(AgentLabelSet(["z", "a", "m"]).to_list(), ["a", "m", "z"])

    def test_to_set_is_independent_copy(self) -> None:
        s = AgentLabelSet(["a"])
        exported = s.to_set()
        exported.add("b")
        self.assertFalse(s.has("b"))

    def test_copy_is_independent(self) -> None:
        s = AgentLabelSet(["a", "b"])
        clone = s.copy()
        clone.add("c")
        self.assertEqual(clone.to_list(), ["a", "b", "c"])
        self.assertEqual(s.to_list(), ["a", "b"])

    def test_contains(self) -> None:
        s = AgentLabelSet(["x"])
        self.assertIn("x", s)
        self.assertNotIn("y", s)

    def test_iter_is_sorted_and_deterministic(self) -> None:
        s = AgentLabelSet(["z", "a", "m"])
        self.assertEqual(list(s), ["a", "m", "z"])
        # Iterating twice yields the same order.
        self.assertEqual(list(s), list(s))

    def test_equality_ignores_order_and_duplicates(self) -> None:
        self.assertEqual(AgentLabelSet(["a", "b"]), AgentLabelSet(["b", "a", "b"]))
        self.assertNotEqual(AgentLabelSet(["a"]), AgentLabelSet(["b"]))

    def test_equality_with_non_labelset_is_not_equal(self) -> None:
        self.assertNotEqual(AgentLabelSet(["a"]), ["a"])
        self.assertFalse(AgentLabelSet(["a"]) == {"a"})

    def test_repr_roundtrips_via_eval(self) -> None:
        s = AgentLabelSet(["b", "a"])
        rebuilt = eval(repr(s))  # noqa: S307 - controlled input
        self.assertEqual(rebuilt, s)


class ChainingTests(unittest.TestCase):
    def test_fluent_chain(self) -> None:
        s = (
            AgentLabelSet()
            .add("a")
            .add_all(["b", "c"])
            .discard("b")
            .discard_all(["c"])
        )
        self.assertEqual(s.to_list(), ["a"])


class MetadataTests(unittest.TestCase):
    def test_version_is_exposed(self) -> None:
        self.assertIsInstance(__version__, str)
        self.assertTrue(__version__)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
