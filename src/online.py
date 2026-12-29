from collections import deque

import numpy as np

from .dsu import DSU

def online_threshold(n, edges, threshold):
    dsu = DSU(n)
    total_weight = 0.0
    accepted = []
    for weight, u, v in edges:
        if weight <= threshold and dsu.union(u, v):
            accepted.append((weight, u, v))
            total_weight += weight
            if dsu.components == 1:
                break
    return dict(
        success=dsu.components == 1,
        total_weight=total_weight,
        accepted=accepted,
        components=dsu.components,
    )

def online_adaptive(n, edges, t0):
    dsu = DSU(n)
    total_weight = 0
    accepted = []

    m = len(edges)

    for i, (weight, u, v) in enumerate(edges):
        frac = i/m
        t = min(1, t0/(1-frac))
        if weight <= t and dsu.union(u,v):
            total_weight+=weight
            accepted.append((weight, u, v))
        if(dsu.components == 1):    break

    return {
        "success": dsu.components == 1,
        "total_weight": total_weight,
        "accepted": accepted,
        "components": dsu.components
    }



def online_bridge(n, edges, t0, adaptive=True):
    dsu = DSU(n)
    graph = [set(range(n)) - {i} for i in range(n)]

    accepted = []
    total_weight = 0
    forced_count = 0
    voluntary_count = 0
    forced_cost = 0
    voluntary_cost = 0
    saving = 0  
    m = len(edges)

    for i, (weight, u, v) in enumerate(edges):
        frac = i / m
        t = min(1, t0 / (1 - frac)) if adaptive else t0

        different = dsu.find(u) != dsu.find(v)
        bridge = different and is_bridge(graph, u, v)#avoid computation if possible
        if different and not bridge:
            saving += t * (1 - t)
        if different and (weight <= t or bridge):
            total_weight+=weight
            accepted.append((weight, u, v))
            dsu.union(u,v)
            if bridge: 
                forced_cost+=weight
                forced_count+=1
            else:
                voluntary_cost+=weight
                voluntary_count+=1
        else:
            graph[u].remove(v)
            graph[v].remove(u)
        if dsu.components == 1:
            break
        
    assert dsu.components == 1
    assert forced_count + voluntary_count == n - 1
    assert len(accepted) == n - 1
    assert np.isclose(forced_cost + voluntary_cost, total_weight)
    return {
        "success": dsu.components == 1,
        "total_weight": total_weight,
        "accepted": accepted,
        "forced_count": forced_count,
        "voluntary_count": voluntary_count,
        "forced_cost": forced_cost,
        "voluntary_cost": voluntary_cost,
        "saving": saving
    }

def is_bridge(graph, u, v):
    queue = deque([u])
    visited = [False]*len(graph)
    visited[u] = True
    while queue:
        w = queue.popleft()
        for i in graph[w]:
            if w == u and i == v:   continue
            if not visited[i]:
                if i == v:  return False
                queue.append(i)
                visited[i] = True
    return True

if __name__ == "__main__":
    import numpy as np
    from .graphs import generate_weighted_graph

    rng = np.random.default_rng(42)

    n = 20
    trials = 200
    t0 = 0.15

    costs = []
    forced_counts = []
    voluntary_counts = []

    for _ in range(trials):
        edges = generate_weighted_graph(n, rng)
        rng.shuffle(edges)

        result = online_bridge(
            n, edges, t0, adaptive=False
        )

        costs.append(result["total_weight"])
        forced_counts.append(result["forced_count"])
        voluntary_counts.append(result["voluntary_count"])

    mean_cost = np.mean(costs)
    mean_forced = np.mean(forced_counts)
    mean_voluntary = np.mean(voluntary_counts)

    theoretical_cost = (
        (n - 1) * t0 / 2
        + (1 - t0) / 2 * mean_forced
    )

    print("Empirical cost:", mean_cost)
    print("Predicted cost:", theoretical_cost)
    print("Mean forced purchases:", mean_forced)
    print("Mean voluntary purchases:", mean_voluntary)