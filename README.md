# cycle-splice

Repair directed cycle covers by swapping pairs of outgoing arcs. This small
Python 3.10+ module emits both a replayable edit log and a locally verifiable
rank certificate. No dependencies. Copy cycle_splice.py into your project.

A successor vector represents one outgoing arc per vertex. It must be a
permutation using only the permitted edges. Vertices are numbered 0 to n−1.
The input below contains the two disjoint cycles (0,1) and (2,3).

>>> from cycle_splice import repair, replay, check_ranks
>>> graph = [[1,3], [0], [3,1], [2]]
>>> cover = [1,0,3,2]
>>> answer = repair(graph, cover)
>>> answer.status, answer.swaps
('found', ((0, 2),))
>>> replay(graph, cover, answer.swaps)
(3, 0, 1, 2)
>>> check_ranks(graph, answer.ranks)
True
>>> repair(graph, cover, limit=1).status
'limit'

A merge cuts one arc from each of two distinct cycles and reconnects the
two paths crosswise. The search backtracks if an earlier choice gets stuck.
An exhausted search rules out only sequences of these merges from the given
cover, **not** a spanning cycle in the graph. Splits, longer exchanges and
alternative initial covers can change the answer. A limit result rules out
nothing. Self-loops are allowed if present, including the one-vertex case.

The verifier checks that rank zero exists and every vertex has an arc to a
vertex of the next rank modulo n. Successive steps from zero force all n
ranks to occur, so each rank occurs once. This costs O(n+m) time including
input validation. Search costs O(limit × n² + m) time in the worst case and
O(n² + m) space, where m counts input edges. Run tests from this directory:

    python -m unittest -q
    python -m doctest README.md

MIT license.
