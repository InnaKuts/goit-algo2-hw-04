from enum import unique
import networkx as nx
import matplotlib.pyplot as plt
from collections import deque

DATA =  [
    ("Термінал 1", "Склад 1", "25"),
    ("Термінал 1", "Склад 2", "20"),
    ("Термінал 1", "Склад 3", "15"),
    ("Термінал 2", "Склад 3", "15"),
    ("Термінал 2", "Склад 4", "30"),
    ("Термінал 2", "Склад 2", "10"),
    ("Склад 1", "Магазин 1", "15"),
    ("Склад 1", "Магазин 2", "10"),
    ("Склад 1", "Магазин 3", "20"),
    ("Склад 2", "Магазин 4", "15"),
    ("Склад 2", "Магазин 5", "10"),
    ("Склад 2", "Магазин 6", "25"),
    ("Склад 3", "Магазин 7", "20"),
    ("Склад 3", "Магазин 8", "15"),
    ("Склад 3", "Магазин 9", "10"),
    ("Склад 4", "Магазин 10", "20"),
    ("Склад 4", "Магазин 11", "10"),
    ("Склад 4", "Магазин 12", "15"),
    ("Склад 4", "Магазин 13", "5"),
    ("Склад 4", "Магазин 14", "10"),
]

def draw_graph(edges):

    # Створюємо граф
    G = nx.DiGraph()
    unique = set()
    for m in edges:
        unique.add(m[0])
        unique.add(m[1])

    G.add_weighted_edges_from(edges)

    # Позиції для малювання графа
    posMap = {
        "super_source": 0,
        "Термінал": 1,
        "Склад": 2,
        "Магазин": 3,
        "super_sink": 4,
    }
    def getPos(name):
        names = name.split(" ")
        if len(names) > 1:
            return int(names[1]), posMap[names[0]]
        return 0, posMap[name]
    pos = {
        name: getPos(name) for name in unique
    }

    # Малюємо граф
    plt.figure(figsize=(20, 6))
    nx.draw(G, pos, with_labels=True, node_size=2000, node_color="skyblue", font_size=12, font_weight="bold", arrows=True)
    labels = nx.get_edge_attributes(G, 'weight')
    nx.draw_networkx_edge_labels(G, pos, edge_labels=labels)

    # Відображаємо граф
    plt.show()


# Функція для пошуку збільшуючого шляху (BFS)
def bfs(capacity_matrix, flow_matrix, source, sink, parent):
    visited = [False] * len(capacity_matrix)
    queue = deque([source])
    visited[source] = True

    while queue:
        current_node = queue.popleft()
        
        for neighbor in range(len(capacity_matrix)):
            # Перевірка, чи є залишкова пропускна здатність у каналі
            if not visited[neighbor] and capacity_matrix[current_node][neighbor] - flow_matrix[current_node][neighbor] > 0:
                parent[neighbor] = current_node
                visited[neighbor] = True
                if neighbor == sink:
                    return True
                queue.append(neighbor)
    
    return False

# Основна функція для обчислення максимального потоку
def edmonds_karp(capacity_matrix, source, sink):
    num_nodes = len(capacity_matrix)
    flow_matrix = [[0] * num_nodes for _ in range(num_nodes)]  # Ініціалізуємо матрицю потоку нулем
    parent = [-1] * num_nodes
    max_flow = 0
    paths = []  # Список для збереження шляхів та їхніх потоків

    # Поки є збільшуючий шлях, додаємо потік
    while bfs(capacity_matrix, flow_matrix, source, sink, parent):
        # Знаходимо мінімальну пропускну здатність уздовж знайденого шляху (вузьке місце)
        path_flow = float('Inf')
        current_node = sink

        # Відновлюємо шлях
        path = []
        while current_node != source:
            previous_node = parent[current_node]
            path_flow = min(path_flow, capacity_matrix[previous_node][current_node] - flow_matrix[previous_node][current_node])
            path.append(current_node)
            current_node = previous_node
        path.append(source)
        path = path[::-1]  # Зворотній порядок, щоб шлях був від source до sink

        # Зберігаємо шлях та його потік
        paths.append((path, path_flow))

        # Оновлюємо потік уздовж шляху, враховуючи зворотний потік
        current_node = sink
        while current_node != source:
            previous_node = parent[current_node]
            flow_matrix[previous_node][current_node] += path_flow
            flow_matrix[current_node][previous_node] -= path_flow
            current_node = previous_node
        
        # Збільшуємо максимальний потік
        max_flow += path_flow

    return (max_flow, paths)

def build_capacity_matrix(unique, edges):
    mapping = {
        name: index for index, name in enumerate(unique)
    }
    m = len(unique)
    matrix = [[0] * m for _ in range(m)]
    for m in edges:
        matrix[mapping[m[0]]][mapping[m[1]]] = int(m[2])
    return (matrix, unique, mapping)

if __name__ == "__main__":
    unique = ["super_source", "super_sink"]
    for m in DATA:
        if m[0] not in unique:
            unique.append(m[0])
    for m in DATA:
        if m[1] not in unique:
            unique.append(m[1])

    edges = DATA + [
         ("super_source", f, 10000) for f in unique if f.startswith("Термінал")
    ] + [
        (f, "super_sink", 10000) for f in unique if f.startswith("Магазин")
    ]
    capacity_matrix, unique, mapping = build_capacity_matrix(unique, edges)
    max_flow, paths = edmonds_karp(capacity_matrix, mapping["super_source"], mapping["super_sink"])
    print(f"Максимальний потік: {max_flow}")
    print("Шляхи та їхні потоки:")
    actual_flows = {(path[1], path[-2]): flow for path, flow in paths}
    all_flows = [
        (source, sink, actual_flows.get((mapping[source], mapping[sink]), 0))
        for source in unique if source.startswith("Термінал") 
        for sink in unique if sink.startswith("Магазин")
    ]
    print("| Термінал    | Магазин    | Фактичний потік | Максимальний потік |")
    print("|:------------|:-----------|:----------------|:-------------------|")
    for (source, sink, actual_flow) in all_flows:
        max_flow_per_path = edmonds_karp(capacity_matrix, mapping[source], mapping[sink])[0]
        if max_flow_per_path == 0:
            continue
        print(f"| {source.ljust(11)} | {sink.ljust(10)} | {str(actual_flow).ljust(15)} | {str(max_flow_per_path).ljust(18)} |")
    draw_graph(DATA)
