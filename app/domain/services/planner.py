
def topological_order(graph: dict) -> list[str]:
    nodes = [n["id"] for n in graph.get("nodes", [])]
    edges = graph.get("edges", [])
    incoming = {n: 0 for n in nodes}
    adj = {n: [] for n in nodes}
    for e in edges:
        u, v = e["from_node"], e["to_node"]
        if u in adj: adj[u].append(v)
        if v in incoming: incoming[v] += 1
    q = [n for n in nodes if incoming[n] == 0]
    order = []
    while q:
        u = q.pop(0)
        order.append(u)
        for v in adj.get(u, []):
            incoming[v] -= 1
            if incoming[v] == 0:
                q.append(v)
    if len(order) != len(nodes):
        raise ValueError("Cycle detected or invalid graph")
    return order

def ready_roots(graph: dict) -> list[str]:
    nodes = [n["id"] for n in graph.get("nodes", [])]
    dsts = {e["to_node"] for e in graph.get("edges", [])}
    return [n for n in nodes if n not in dsts]
