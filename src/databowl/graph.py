"""Build a player-proximity graph from a single tracking frame.

Design:
  - Nodes  : one per player, keyed by nflId
  - Edges  : between any two players whose Euclidean distance ≤ proximity_threshold
  - Weight : the actual distance (smaller = closer = stronger connection)
  - Sparse : adjacency stored as scipy.sparse.csr_matrix so the full 22×22
             matrix never materialises unnecessarily

scipy.spatial.cKDTree finds neighbours in O(n log n);
scipy.sparse.csgraph provides connected-components and shortest-path traversal.
networkx is built from the sparse matrix for centrality algorithms that
scipy.sparse.csgraph does not expose (closeness, betweenness).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import networkx as nx
import numpy as np
import pandas as pd
import scipy.sparse as sp
from scipy.spatial import cKDTree


DEFAULT_THRESHOLD = 5.0  # yards — roughly one gap in a defensive formation


@dataclass
class ProximityGraph:
    """Container for one frame's player-proximity graph.

    Attributes:
        adj        : sparse upper-triangle CSR adjacency (weight = distance)
        node_ids   : nflId for each row/col index
        node_attrs : dict mapping nflId → attribute dict (team, name, x, y, is_ball_carrier)
        threshold  : distance threshold used to build edges (yards)
        nx_graph   : NetworkX graph (lazy, built on first access)
    """

    adj: sp.csr_matrix
    node_ids: np.ndarray
    node_attrs: dict[int, dict[str, Any]]
    threshold: float
    _nx_graph: nx.Graph | None = field(default=None, repr=False, compare=False)

    @property
    def nx_graph(self) -> nx.Graph:
        if self._nx_graph is None:
            self._nx_graph = _sparse_to_nx(self.adj, self.node_ids, self.node_attrs)
        return self._nx_graph

    def n_nodes(self) -> int:
        return len(self.node_ids)

    def n_edges(self) -> int:
        # adj stores both (i,j) and (j,i) for each undirected edge, so halve nnz
        return self.adj.nnz // 2


def build_proximity_graph(
    frame: pd.DataFrame,
    proximity_threshold: float = DEFAULT_THRESHOLD,
) -> ProximityGraph:
    """Build a player-proximity graph from a single-frame tracking DataFrame.

    Args:
        frame: DataFrame with columns nflId, x, y, team, displayName.
               Optional column is_ball_carrier (bool).
        proximity_threshold: Maximum distance (yards) for an edge to exist.

    Returns:
        ProximityGraph with sparse adjacency and node metadata.
    """
    frame = frame.reset_index(drop=True)
    coords = frame[["x", "y"]].to_numpy(dtype=float)
    node_ids = frame["nflId"].to_numpy()
    n = len(node_ids)

    has_carrier = "is_ball_carrier" in frame.columns

    node_attrs: dict[int, dict[str, Any]] = {}
    for _, row in frame.iterrows():
        nfl_id = int(row["nflId"])
        node_attrs[nfl_id] = {
            "team": str(row["team"]),
            "name": str(row["displayName"]),
            "x": float(row["x"]),
            "y": float(row["y"]),
            "is_ball_carrier": bool(row["is_ball_carrier"]) if has_carrier else False,
        }

    if n == 0:
        return ProximityGraph(
            adj=sp.csr_matrix((0, 0), dtype=float),
            node_ids=node_ids,
            node_attrs=node_attrs,
            threshold=proximity_threshold,
        )

    tree = cKDTree(coords)
    pairs = tree.query_pairs(r=proximity_threshold, output_type="ndarray")

    if len(pairs) == 0:
        adj = sp.csr_matrix((n, n), dtype=float)
    else:
        rows, cols = pairs[:, 0], pairs[:, 1]
        dists = np.linalg.norm(coords[rows] - coords[cols], axis=1)

        # Symmetric sparse matrix (store both triangles so traversal is straightforward)
        data = np.concatenate([dists, dists])
        row_idx = np.concatenate([rows, cols])
        col_idx = np.concatenate([cols, rows])
        adj = sp.csr_matrix((data, (row_idx, col_idx)), shape=(n, n))

    return ProximityGraph(
        adj=adj,
        node_ids=node_ids,
        node_attrs=node_attrs,
        threshold=proximity_threshold,
    )


def _sparse_to_nx(
    adj: sp.csr_matrix,
    node_ids: np.ndarray,
    node_attrs: dict[int, dict[str, Any]],
) -> nx.Graph:
    g = nx.Graph()
    for nfl_id, attrs in node_attrs.items():
        g.add_node(nfl_id, **attrs)
    cx = sp.coo_matrix(adj)
    for i, j, w in zip(cx.row, cx.col, cx.data):
        if i < j:  # avoid duplicate undirected edges
            g.add_edge(int(node_ids[i]), int(node_ids[j]), weight=w)
    return g
