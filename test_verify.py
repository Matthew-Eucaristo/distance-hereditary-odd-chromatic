#!/usr/bin/env python3
"""Independent unit tests for distance-hereditary odd coloring verification."""

import random
import unittest

import verify


class TestDistanceHereditaryOddChromatic(unittest.TestCase):
    def test_h3_gadget_exhaustive(self) -> None:
        verify.verify_H3_gadget_exhaustive()

    def test_d2_exact_chi_o_6(self) -> None:
        n, adj = verify.build_D_omega(2)
        self.assertEqual(n, 14)
        self.assertTrue(verify.is_connected(n, adj))
        self.assertIsNotNone(verify.is_bipartite(n, adj))
        self.assertTrue(verify.is_distance_hereditary(n, adj))
        self.assertEqual(verify.clique_number(n, adj), 2)
        self.assertIsNone(verify.has_odd_k_coloring(n, adj, 5))
        c6 = verify.has_odd_k_coloring(n, adj, 6)
        self.assertIsNotNone(c6)
        assert c6 is not None
        self.assertTrue(verify.verify_odd_coloring(n, adj, c6))

    def test_d_omega_family(self) -> None:
        for w in (2, 3, 4, 5):
            n, adj = verify.build_D_omega(w)
            self.assertEqual(n, 7 * w)
            self.assertTrue(verify.is_connected(n, adj))
            self.assertTrue(verify.is_distance_hereditary(n, adj))
            self.assertEqual(verify.clique_number(n, adj), w)
            col, k = verify.odd_color_dh_constructive(n, adj)
            self.assertEqual(k, w)
            self.assertTrue(verify.verify_odd_coloring(n, adj, col))
            self.assertLessEqual(max(col) + 1, 3 * w)

    def test_small_classic_dh_graphs(self) -> None:
        # K_1, K_2, P_3, C_4, K_{2,4}, K_{2,2,2}
        cases = [
            (1, [], 1),
            (2, [(0, 1)], 2),
            (3, [(0, 1), (1, 2)], 2),
            (4, [(0, 1), (1, 2), (2, 3), (3, 0)], 2),
            (6, [(i, j) for i in (0, 1) for j in (2, 3, 4, 5)], 2),
            (6, [(i, j) for i in range(6) for j in range(i + 1, 6) if i // 2 != j // 2], 3),
        ]
        for n, edges, expected_w in cases:
            adj = [set() for _ in range(n)]
            for u, v in edges:
                adj[u].add(v)
                adj[v].add(u)
            self.assertTrue(verify.is_distance_hereditary(n, adj))
            self.assertEqual(verify.clique_number(n, adj), expected_w)
            col, k = verify.odd_color_dh_constructive(n, adj)
            self.assertEqual(k, expected_w)
            self.assertTrue(verify.verify_odd_coloring(n, adj, col))
            self.assertLessEqual(max(col) + 1, 3 * expected_w)

    def test_theorem2_arbitrary_independent_sets(self) -> None:
        rng = random.Random(42)
        for _ in range(150):
            n = rng.randint(5, 20)
            adj = verify.random_dh(n, rng)
            # random maximal independent set
            order = list(range(n))
            rng.shuffle(order)
            ind: set[int] = set()
            for v in order:
                if all(u not in ind for u in adj[v]):
                    ind.add(v)
            adj_i = [set() for _ in range(n)]
            for u in ind:
                for v in adj[u]:
                    adj_i[u].add(v)
                    adj_i[v].add(u)
            self.assertTrue(verify.is_distance_hereditary(n, adj_i))
            sub = verify.one_sided_3color(n, adj_i, ind)
            for v in range(n):
                if v not in ind and adj_i[v]:
                    cnt: dict[int, int] = {}
                    for u in adj_i[v]:
                        cnt[sub[u]] = cnt.get(sub[u], 0) + 1
                    self.assertTrue(any(c % 2 == 1 for c in cnt.values()))


if __name__ == "__main__":
    unittest.main()
