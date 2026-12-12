"""Exact MST totals; one environment-directed input/output file per case."""
import os


def kruskal(n, edges):
    # A bounded sample chooses only a work partition, never a correctness cutoff.
    # Every edge above it remains available if the light prefix does not connect.
    count = len(edges)
    if not count:
        return -1
    sample = [edges[i][0] for i in range(0, count, max(1, count // 1024))]
    sample.sort()
    same = sample[0] == sample[-1] and all(e[0] == sample[0] for e in edges)
    if same:
        tail = None
    elif count > 4 * n and count > 4096:
        budget = 6.0 if count > 32 * n else 1.5
        cutoff = sample[min(len(sample) - 1, max(0, int(len(sample) * budget * n / count)))]
        light = []
        tail = []
        if sample.count(cutoff) > len(sample) // 4:
            # Equal-weight edges may follow lighter ones in any endpoint order.
            equal = []
            for edge in edges:
                if edge[0] < cutoff:
                    light.append(edge)
                elif edge[0] == cutoff:
                    equal.append(edge)
                else:
                    tail.append(edge)
            light.sort()
            light.extend(equal)
        else:
            for edge in edges:
                (light if edge[0] <= cutoff else tail).append(edge)
            light.sort()
        edges = light
    else:
        tail = None
        edges.sort()
    parent = list(range(n))
    size = [1] * n
    total = 0
    remaining = n - 1
    for weight, u, v in edges:
        while parent[u] != u:
            parent[u] = parent[parent[u]]
            u = parent[u]
        while parent[v] != v:
            parent[v] = parent[parent[v]]
            v = parent[v]
        if u != v:
            if size[u] < size[v]:
                u, v = v, u
            parent[v] = u
            size[u] += size[v]
            total += weight
            remaining -= 1
            if not remaining:
                return total
    if tail:
        # Flatten once: the heavier scan then needs only two array lookups.
        for vertex in range(n):
            root = vertex
            while parent[root] != root:
                parent[root] = parent[parent[root]]
                root = parent[root]
            parent[vertex] = root
        crossing = [(weight, parent[u], parent[v])
                    for weight, u, v in tail if parent[u] != parent[v]]
        crossing.sort()
        for weight, u, v in crossing:
            while parent[u] != u:
                parent[u] = parent[parent[u]]
                u = parent[u]
            while parent[v] != v:
                parent[v] = parent[parent[v]]
                v = parent[v]
            if u != v:
                if size[u] < size[v]:
                    u, v = v, u
                parent[v] = u
                size[u] += size[v]
                total += weight
                remaining -= 1
                if not remaining:
                    return total
    return -1


def prim(n, edges):
    from heapq import heappop, heappush
    adjacency = [[] for _ in range(n)]
    for weight, u, v in edges:
        adjacency[u].append((weight, v))
        adjacency[v].append((weight, u))
    seen = bytearray(n)
    best = [None] * n
    best[0] = 0
    heap = [(0, 0)]
    total = 0
    remaining = n
    while heap:
        weight, u = heappop(heap)
        if seen[u]:
            continue
        seen[u] = 1
        total += weight
        remaining -= 1
        if not remaining:
            return total
        for cost, v in adjacency[u]:
            if not seen[v] and (best[v] is None or cost < best[v]):
                best[v] = cost
                heappush(heap, (cost, v))
    return -1


def solve(data):
    values = map(int, data.split())
    n = next(values)
    m = next(values)
    if n == 1:
        return 0
    if m < n - 1:
        return -1
    edges = [(w, u, v) for u, v, w in zip(values, values, values) if u != v]
    # On small, moderately dense graphs, heap Prim wins the measured crossover.
    if n <= 32 and 8 * n <= len(edges) <= 4096:
        return prim(n, edges)
    return kruskal(n, edges)


def main():
    # The numeric graph structures are acyclic; reference counts reclaim them.
    import gc
    gc.disable()
    source = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    target = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(target, exist_ok=True)
    for name in os.listdir(source):
        if name.endswith('.in'):
            with open(os.path.join(source, name), 'rb') as stream:
                answer = solve(stream.read())
            with open(os.path.join(target, name[:-3] + '.out'), 'w') as stream:
                stream.write(str(answer) + '\n')


if __name__ == '__main__':
    main()
