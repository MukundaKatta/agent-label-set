# agent-label-set

Mutable string label set with set operations for LLM agent runs.

```python
from agent_label_set import AgentLabelSet

labels = AgentLabelSet(["tool:search", "phase:retrieval", "retry"])

labels.add("phase:synthesis")
labels.discard("retry")

print(labels.has("tool:search"))          # True
print(labels.has_all(["tool:search"]))    # True
print(labels.with_prefix("phase:"))      # ["phase:retrieval", "phase:synthesis"]
print("phase:retrieval" in labels)        # True

other = AgentLabelSet(["tool:search", "verified"])
print(labels.intersection(other).to_list())  # ["tool:search"]
print(labels.union(other).to_list())
```

## Install

```bash
pip install agent-label-set
```

## Features

- Sorted outputs (`to_list()`, `__iter__`, `with_prefix`) for determinism
- Set operations returning new `AgentLabelSet`: `union`, `intersection`, `difference`, `symmetric_difference`
- Predicates: `is_subset`, `is_superset`, `is_disjoint`
- Fluent chaining: `add`, `add_all`, `discard`, `discard_all`, `discard_prefix`, `clear`
- `has_any(labels)` and `has_all(labels)` for multi-label checks
- `with_prefix(prefix)` for namespace-style label queries
- Fully type-hinted and ships a PEP 561 `py.typed` marker
- Zero runtime dependencies

## API

```python
s = AgentLabelSet(labels=None)

s.add(label)                  -> self
s.add_all(labels)             -> self
s.discard(label)              -> self
s.discard_all(labels)         -> self
s.discard_prefix(prefix)      -> self
s.clear()                     -> self

s.has(label)                  -> bool
s.has_any(labels)             -> bool
s.has_all(labels)             -> bool
s.with_prefix(prefix)         -> list[str]
s.count()                     -> int
s.is_empty()                  -> bool

s.union(other)                -> AgentLabelSet
s.intersection(other)         -> AgentLabelSet
s.difference(other)           -> AgentLabelSet
s.symmetric_difference(other) -> AgentLabelSet
s.is_subset(other)            -> bool
s.is_superset(other)          -> bool
s.is_disjoint(other)          -> bool

s.to_list()                   -> list[str]
s.to_set()                    -> set[str]
s.copy()                      -> AgentLabelSet
```

`AgentLabelSet` also supports the usual protocols: `len(s)`, `label in s`,
iteration (in sorted order), `==`, and `repr()`.

## Development

The test suite can be run two ways:

```bash
# Standard library only — no third-party dependencies required:
python3 -m unittest discover -s tests

# Or with pytest (installed via the optional dev extra):
pip install -e ".[dev]"
pytest tests/ -q
```

Both suites import and exercise the real code; the `unittest` suite works on a
fresh checkout without installing anything.

## License

MIT
