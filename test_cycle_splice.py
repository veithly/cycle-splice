import itertools
import unittest
from cycle_splice import check_ranks, repair, replay


class SpliceTests(unittest.TestCase):
    def test_all_small_graphs_and_rank_vectors(self):
        for n in (1, 2, 3):
            for bits in range(1 << (n*n)):
                g = [[j for j in range(n) if bits >> (n*i+j) & 1] for i in range(n)]
                for r in itertools.product(range(n), repeat=n):
                    expected = len(set(r)) == n and all(
                        r.index((r[i]+1) % n) in g[i] for i in range(n))
                    self.assertEqual(check_ranks(g, r), expected)

    def test_invalid(self):
        for g, s in [([], []), ([[0]], [True]), ([[True]], [0]),
                     ([[1], []], [1, 0]), ([[1], [1]], [1, 1])]:
            with self.assertRaises(ValueError):
                repair(g, s)
        for n in (0, -1, True, 1.1):
            with self.assertRaises(ValueError):
                repair([[0]], [0], limit=n)
        for r in ([], [True], [1], [-1], [0, 0]):
            self.assertFalse(check_ranks([[0]], r))

    def test_backtrack(self):
        # Merging 0 and 2 first fails. Merging 0 and 3 first succeeds.
        g = [[0, 1, 2, 3], [1, 3], [2, 0, 1], [3, 0]]
        s = [0, 1, 2, 3]
        ans = repair(g, s)
        self.assertEqual(ans.status, "found")
        self.assertTrue(check_ranks(g, ans.ranks))
        self.assertEqual(len(ans.swaps), 3)
        self.assertEqual(ans.examined, 5)
        result = replay(g, s, ans.swaps)
        self.assertEqual(tuple(ans.ranks[v] for v in result),
                         tuple((x+1) % 4 for x in ans.ranks))

    def test_not_an_impossibility_proof(self):
        g = [[0, 1], [1, 2], [2, 0]]
        self.assertEqual(repair(g, [0, 1, 2]).status, "exhausted")
        self.assertTrue(check_ranks(g, [0, 1, 2]))

    def test_reject_split_or_illegal(self):
        for change in [(0, 1), (0, 2), (-1, 3)]:
            with self.assertRaises(ValueError):
                replay([[1], [0], [3], [2]], [1, 0, 3, 2], [change])

    def test_singleton_and_budget(self):
        self.assertEqual(repair([[0]], [0]).ranks, (0,))
        self.assertEqual(repair([[0, 1], [1, 0]], [0, 1], limit=1).status, "limit")
        self.assertEqual(repair([[0], [1]], [0, 1], limit=1).status, "exhausted")
