from collections import deque


def has_isolated_vertex(graph):
    return any(not neighbors for neighbors in graph)


def is_connected(graph):
    if not graph:
        return False
    visited = [False] * len(graph)
    visited[0] = True
    queue = deque([0])
    while queue:
        u = queue.popleft()
        for v in graph[u]:
            if not visited[v]:
                visited[v] = True
                queue.append(v)
    return all(visited)

def observe(graph):
    if len(graph) < 2:
        raise ValueError("The paired comparison requires n >= 2")
    connected = is_connected(graph)
    no_isolated = not has_isolated_vertex(graph)
    assert not connected or no_isolated  # n >= 2
    return int(connected), int(no_isolated)
