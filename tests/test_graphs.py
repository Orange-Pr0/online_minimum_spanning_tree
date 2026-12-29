from itertools import combinations, permutations
import unittest
import numpy as np
from src.graphs import generate_graph, batched_graph, generate_weighted_graph
from src.connectivity import observe, is_connected
from src.dsu import DSU
from src.mst import kruskal
from src.online import online_bridge, online_threshold
from src.experiments import compare_policies, component_sweep, run_experiment


def count_components(graph):
    seen = set()
    components = 0
    for start in range(len(graph)):
        if start in seen:
            continue
        components += 1
        stack = [start]
        while stack:
            u = stack.pop()
            if u not in seen:
                seen.add(u)
                stack.extend(graph[u])
    return components


class GraphTests(unittest.TestCase):
    def test_generators_match(self):
        for p in (0, 0.08, 0.5, 1):
            self.assertEqual(
                generate_graph(25, p, np.random.default_rng(9)),
                batched_graph(25, p, np.random.default_rng(9)),
            )

    def test_boundary_cases(self):
        self.assertTrue(is_connected([[]]))
        for p in (0, 1):
            result = run_experiment(5, p, 4, np.random.default_rng(1))
            self.assertEqual(result["connectivity"], p)
            self.assertEqual(result["gap"], 0)

    def test_four_vertices(self):
        pairs = list(combinations(range(4), 2))
        count = 0
        for mask in range(64):
            g = [[] for _ in range(4)]
            for bit, (u, v) in enumerate(pairs):
                if mask & (1 << bit):
                    g[u].append(v)
                    g[v].append(u)
            x, y = observe(g)
            count += y - x
        self.assertEqual(count, 3)

    def test_merge(self):
        d = DSU(5)
        for e in [(0, 1), (2, 3), (1, 2)]:
            self.assertTrue(d.union(*e))
        self.assertFalse(d.union(0, 3))
        self.assertEqual(d.components, 2)
        self.assertEqual(d.size[d.find(3)], 4)

    def test_cycle(self):
        edges = [
            (0.1, 0, 1),
            (0.2, 1, 2),
            (0.3, 0, 2),
            (0.7, 0, 3),
            (0.8, 1, 3),
            (0.9, 2, 3),
        ]
        tree, cost = kruskal(4, edges[::-1])
        self.assertAlmostEqual(cost, 1)
        self.assertEqual(len(tree), 3)
        with self.assertRaises(ValueError):
            kruskal(4, edges[:3])

    def test_cap_and_order(self):
        edges = [(0.8, 0, 1), (0.2, 1, 2), (0.3, 0, 2)]
        self.assertFalse(online_threshold(3, edges, 0.25)["success"])
        self.assertAlmostEqual(online_threshold(3, edges, 0.3)["total_weight"], 0.5)
        self.assertAlmostEqual(online_threshold(3, edges, 1)["total_weight"], 1)

    def test_bottleneck(self):
        rng = np.random.default_rng(35)
        for _ in range(20):
            edges = generate_weighted_graph(10, rng)
            rng.shuffle(edges)
            tree, cost = kruskal(10, edges)
            for cap in [0, 0.2, 0.4, tree[-1][0], 1]:
                result = online_threshold(10, edges, cap)
                self.assertEqual(result["success"], tree[-1][0] <= cap)
                if result["success"]:
                    self.assertGreaterEqual(result["total_weight"] + 1e-12, cost)

    def test_partial_cost_excluded(self):
        raw, summary = compare_policies(10, 30, [-2, 0, 1])
        self.assertTrue(raw.loc[~raw.success, "tree_cost"].isna().all())
        self.assertEqual(summary.loc["greedy", "completed"], 30)
        self.assertTrue(summary.success.is_monotonic_increasing)

    def test_bridge_rule_all_orders(self):
        # Only two edges are under the cap, so one purchase must exceed it.
        prices = [0.1, 0.9, 0.8, 0.2, 0.7, 0.95]
        edges = [(w, u, v) for w, (u, v) in zip(prices, combinations(range(4), 2))]
        for order in permutations(edges):
            for adaptive in (False, True):
                result = online_bridge(4, order, 0.3, adaptive=adaptive)
                dsu = DSU(4)
                for _, u, v in result["accepted"]:
                    self.assertTrue(dsu.union(u, v))
                self.assertEqual(dsu.components, 1)
                if not adaptive:
                    self.assertEqual(sum(w > 0.3 for w, _, _ in result["accepted"]), 1)

    def test_component_sweep(self):
        caps = np.linspace(0, 0.6, 13)
        for seed in range(20):
            counts = component_sweep(12, caps, np.random.default_rng(seed))
            edges = generate_weighted_graph(12, np.random.default_rng(seed))
            for cap, count in zip(caps, counts):
                graph = [[] for _ in range(12)]
                for w, u, v in edges:
                    if w <= cap:
                        graph[u].append(v)
                        graph[v].append(u)
                self.assertEqual(count, count_components(graph))
