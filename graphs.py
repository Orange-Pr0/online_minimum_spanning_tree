import numpy as np
from functools import lru_cache


@lru_cache(maxsize=4)
def pairs(n):
    return np.triu_indices(n, k=1)


def batched_graph(n, p, rng):
    u, v = pairs(n)
    keep = rng.random(len(u)) < p
    graph = [[] for _ in range(n)]
    for i, j in zip(u[keep].tolist(), v[keep].tolist()):
        graph[i].append(j)
        graph[j].append(i)
    return graph


def generate_graph(n, p, rng):
    graph = [[] for _ in range(n)]
    for u in range(n):
        for v in range(u + 1, n):
            if rng.random() < p:
                graph[u].append(v)
                graph[v].append(u)
    return graph


def generate_weighted_graph(n, rng):
    return [(rng.random(), u, v) for u in range(n) for v in range(u + 1, n)]
