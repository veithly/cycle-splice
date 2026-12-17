"""Auditable directed cycle-cover repair by two-arc exchanges.

The search is exact for monotone merges, not a general nonexistence test.
No third-party dependencies; Python 3.10+.
"""
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from itertools import combinations

Graph = Iterable[Iterable[int]]
State = tuple[int, ...]
Step = tuple[int, int]


@dataclass(frozen=True)
class Outcome:
    """On success, replay swaps against the original successor vector."""

    status: str
    examined: int
    swaps: tuple[Step, ...] = ()
    ranks: State = ()


def _valid(v: int, n: int) -> bool:
    return type(v) is int and 0 <= v < n


def _graph(adjacency: Graph) -> tuple[frozenset[int], ...]:
    rows = tuple(tuple(row) for row in adjacency)
    if not rows or any(not _valid(v, len(rows)) for row in rows for v in row):
        raise ValueError("vertices must be integers in a nonempty 0..n-1")
    return tuple(map(frozenset, rows))


def _cover(rows: tuple[frozenset[int], ...], successor: Sequence[int]) -> State:
    s = tuple(successor)
    n = len(rows)
    if (len(s) != n or any(not _valid(v, n) or v not in rows[u]
                           for u, v in enumerate(s)) or len(set(s)) != n):
        raise ValueError("expected a permutation made of allowed arcs")
    return s


def _parts(s: State) -> State:
    labels = [-1] * len(s)
    for v in range(len(s)):
        u = v
        while labels[u] < 0:
            labels[u] = v
            u = s[u]
    return tuple(labels)


def _ranks(s: State) -> State:
    ranks = [-1] * len(s)
    u = 0
    for position in range(len(s)):
        ranks[u] = position
        u = s[u]
    return tuple(ranks)


def check_ranks(adjacency: Graph, ranks: Sequence[int]) -> bool:
    """Test a spanning cycle locally without a global permutation check.

    Starting at a zero forces each successive residue to occur. Since the
    number of vertices equals the modulus, every residue occurs exactly once.
    """
    rows = _graph(adjacency)
    n = len(rows)
    r = tuple(ranks)
    return (len(r) == n and all(_valid(v, n) for v in r) and 0 in r and
            all(any(r[v] == (r[u] + 1) % n for v in row)
                for u, row in enumerate(rows)))


def replay(adjacency: Graph, successor: Sequence[int], swaps: Iterable[Step]) -> State:
    """Apply a legal merge log, rejecting split operations and illegal arcs.

    A partial log is allowed; the result is another successor vector.
    """
    rows = _graph(adjacency)
    s = list(_cover(rows, successor))
    n = len(s)
    for i, j in swaps:
        if not _valid(i, n) or not _valid(j, n):
            raise ValueError("invalid vertex")
        parts = _parts(tuple(s))
        if parts[i] == parts[j] or s[i] not in rows[j] or s[j] not in rows[i]:
            raise ValueError("not an allowed merge")
        s[i], s[j] = s[j], s[i]
    return tuple(s)


def repair(adjacency: Graph, successor: Sequence[int], *, limit: int = 10000) -> Outcome:
    """Search the tree of allowed monotone merges by deterministic DFS.

    The limit counts visited covers. The algorithm does not search alternate
    starting covers or exchanges that would split a cycle. A repeated cover
    reached along another exchange order counts again.
    """
    rows = _graph(adjacency)
    initial = _cover(rows, successor)
    if type(limit) is not int or limit < 1:
        raise ValueError("limit must be a positive integer")

    def choices(s: State, groups: State):
        for i, j in combinations(range(len(s)), 2):
            if groups[i] != groups[j] and s[i] in rows[j] and s[j] in rows[i]:
                child = list(s)
                child[i], child[j] = child[j], child[i]
                yield tuple(child), (i, j)

    stack = [iter([(initial, None)])]
    history: list[Step] = []
    examined = 0
    while stack:
        item = next(stack[-1], None)
        if item is None:
            stack.pop()
            if history:
                history.pop()
            continue
        if examined >= limit:
            return Outcome("limit", examined)
        s, step = item
        if step is not None:
            history.append(step)
        examined += 1
        groups = _parts(s)
        if not any(groups):
            return Outcome("found", examined, tuple(history), _ranks(s))
        stack.append(choices(s, groups))
    return Outcome("exhausted", examined)
