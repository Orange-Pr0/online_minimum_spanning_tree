from .dsu import DSU


def kruskal(n, edges):
    dsu = DSU(n)
    mst = []
    total_weight = 0.0
    for weight, u, v in sorted(edges):
        if dsu.union(u, v):
            mst.append((weight, u, v))
            total_weight += weight
            if dsu.components == 1:
                break
    if dsu.components != 1:
        raise ValueError("No spanning tree exists")
    return mst, total_weight
