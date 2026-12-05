import math
import matplotlib.pyplot as plt
import networkx as nx

# ============================================================
# ALPHA-BETA PRUNING : GAME TREE + VISUALIZATION
# ============================================================

# ---------------------- GAME TREE ----------------------------
print("Ayush R Kallingal\n1WN24CS057")
tree = {
    "name": "A", "type": "MAX", "children": [
        {
            "name": "B", "type": "MIN", "children": [
                {
                    "name": "D", "type": "MAX", "children": [
                        {"name": "H", "value": 10},
                        {"name": "I", "value": 9}
                    ]
                },
                {
                    "name": "E", "type": "MAX", "children": [
                        {"name": "J", "value": 14},
                        {"name": "K", "value": 18}
                    ]
                }
            ]
        },
        {
            "name": "C", "type": "MIN", "children": [
                {
                    "name": "F", "type": "MAX", "children": [
                        {"name": "L", "value": 5},
                        {"name": "M", "value": 4}
                    ]
                },
                {
                    "name": "G", "type": "MAX", "children": [
                        {"name": "N", "value": 50},
                        {"name": "O", "value": 3}
                    ]
                }
            ]
        }
    ]
}


# ---------------------- ALPHA-BETA ---------------------------

visited = set()
pruned = set()
pruned_edges = set()


def mark_pruned(node, parent=None):
    """Mark a node and its entire subtree as pruned."""

    pruned.add(node["name"])

    if parent:
        pruned_edges.add((parent, node["name"]))

    for child in node.get("children", []):
        mark_pruned(child, node["name"])


def alpha_beta(node, alpha, beta, maximizing):
    """Perform Alpha-Beta Pruning recursively."""

    name = node["name"]
    visited.add(name)

    # Terminal node
    if "value" in node:
        return node["value"]

    value = -math.inf if maximizing else math.inf

    for i, child in enumerate(node["children"]):

        result = alpha_beta(child, alpha, beta, not maximizing)

        if maximizing:
            value = max(value, result)
            alpha = max(alpha, value)

        else:
            value = min(value, result)
            beta = min(beta, value)

        # Store evaluated value
        node["value"] = value
        node["alpha"] = alpha
        node["beta"] = beta

        # Pruning condition
        if alpha >= beta:

            # Mark all remaining children as pruned
            for remaining in node["children"][i + 1:]:
                mark_pruned(remaining, name)

            break

    return value


# ---------------------- EXECUTION ----------------------------

optimal_value = alpha_beta(
    tree,
    -math.inf,
    math.inf,
    True
)

print("\n========== ALPHA-BETA PRUNING ==========")
print("Optimal Value:", optimal_value)
print("Visited Nodes:", sorted(visited))
print("Pruned Nodes :", sorted(pruned))


# ---------------------- TREE LAYOUT --------------------------

G = nx.DiGraph()


def build_graph(node, parent=None):
    name = node["name"]

    G.add_node(name, data=node)

    if parent:
        G.add_edge(parent, name)

    for child in node.get("children", []):
        build_graph(child, name)


build_graph(tree)


# Assign x-position based on leaf positions
pos = {}
leaf_counter = [0]


def calculate_positions(node, depth=0):
    name = node["name"]
    children = node.get("children", [])

    if not children:
        x = leaf_counter[0]
        leaf_counter[0] += 1

    else:
        child_positions = []

        for child in children:
            calculate_positions(child, depth + 1)
            child_positions.append(pos[child["name"]][0])

        x = sum(child_positions) / len(child_positions)

    pos[name] = (x, -depth)


calculate_positions(tree)


# ---------------------- VISUALIZATION -----------------------

plt.figure(figsize=(16, 9))

# Node colors
colors = []

for node in G.nodes:
    data = G.nodes[node]["data"]

    if node in pruned:
        colors.append("lightgray")

    elif "value" in data and "children" not in data:
        colors.append("gold")

    elif data.get("type") == "MAX":
        colors.append("skyblue")

    else:
        colors.append("lightgreen")


# Normal edges
normal_edges = [
    edge for edge in G.edges
    if edge not in pruned_edges
]

nx.draw_networkx_edges(
    G, pos,
    edgelist=normal_edges,
    edge_color="black",
    width=2
)

# Pruned edges
nx.draw_networkx_edges(
    G, pos,
    edgelist=list(pruned_edges),
    edge_color="red",
    style="dashed",
    width=2.5
)

# Nodes
nx.draw_networkx_nodes(
    G, pos,
    node_color=colors,
    node_size=2600,
    edgecolors="black"
)

# Labels
labels = {}

for node in G.nodes:
    data = G.nodes[node]["data"]

    if node in pruned:
        labels[node] = f"{node}\nPRUNED"

    elif "value" in data and "children" not in data:
        labels[node] = f"{node}\n{data['value']}"

    else:
        labels[node] = (
            f"{node} ({data['type']})\n"
            f"Value = {data['value']}\n"
            f"α = {data['alpha']}\n"
            f"β = {data['beta']}"
        )

nx.draw_networkx_labels(
    G, pos,
    labels=labels,
    font_size=9,
    font_weight="bold"
)

# Title
plt.title(
    f"Alpha-Beta Pruning Game Tree\nOptimal Value = {optimal_value}",
    fontsize=18,
    fontweight="bold"
)

plt.text(
    0.01, 0.97,
    "MAX = Blue | MIN = Green | Leaf = Yellow | Pruned = Grey\nAyush R Kallingal | 1WN24CS057",
    transform=plt.gca().transAxes,
    fontsize=11
)

plt.axis("off")
plt.tight_layout()
plt.show()
