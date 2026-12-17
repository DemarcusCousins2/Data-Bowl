"""Compute graph metrics for a player-proximity graph.

Metrics returned
----------------
degree          : number of players within threshold distance
degree_centrality : degree / (n_nodes - 1), range [0, 1]
closeness_centrality  : networkx closeness (uses edge weight as distance)
betweenness_centrality: networkx betweenness (uses edge weight as distance)
isolation_score : for the ball carrier, 1 - degree_centrality (higher → more isolated)
n_components    : connected components via scipy.sparse.csgraph
component_label : which component each player belongs to
"""

from __future__ import annotations

import networkx as nx
import numpy as np
import pandas as pd
import scipy.sparse.csgraph as csgraph

from .graph import ProximityGraph


def compute_metrics(pg: ProximityGraph) -> pd.DataFrame:
    """Return a DataFrame of per-player graph metrics.

    One row per player, indexed by nflId.
    """
    g = pg.nx_graph
    n = pg.n_nodes()

    # --- scipy: connected components ---
    n_comp, labels = csgraph.connected_components(pg.adj, directed=False)

    # --- scipy: degree from sparse adjacency ---
    degrees = np.diff(pg.adj.indptr)  # row nnz = degree for symmetric adj

    # --- networkx: centrality measures ---
    # Edge weight = Euclidean distance (yards).  NetworkX treats weight as COST
    # for both closeness (distance="weight") and betweenness (weight="weight"),
    # so smaller distance → cheaper path → higher centrality, which is correct.
    closeness = nx.closeness_centrality(g, distance="weight")
    betweenness = nx.betweenness_centrality(g, weight="weight", normalized=True)

    degree_centrality = {nid: (deg / (n - 1)) if n > 1 else 0.0
                         for nid, deg in zip(pg.node_ids, degrees)}

    rows = []
    for idx, nfl_id in enumerate(pg.node_ids):
        nfl_id = int(nfl_id)
        attrs = pg.node_attrs[nfl_id]
        is_bc = attrs.get("is_ball_carrier", False)
        dc = degree_centrality[nfl_id]
        rows.append(
            {
                "nflId": nfl_id,
                "displayName": attrs["name"],
                "team": attrs["team"],
                "is_ball_carrier": is_bc,
                "degree": int(degrees[idx]),
                "degree_centrality": round(dc, 4),
                "closeness_centrality": round(closeness.get(nfl_id, 0.0), 4),
                "betweenness_centrality": round(betweenness.get(nfl_id, 0.0), 4),
                "isolation_score": round(1.0 - dc, 4) if is_bc else None,
                "component": int(labels[idx]),
                "n_components": int(n_comp),
            }
        )

    return pd.DataFrame(rows).set_index("nflId")


def summarise(metrics: pd.DataFrame) -> dict:
    """Return a plain-dict summary suitable for printing or logging."""
    bc = metrics[metrics["is_ball_carrier"]]
    return {
        "n_players": len(metrics),
        "n_components": int(metrics["n_components"].iloc[0]),
        "mean_degree": round(float(metrics["degree"].mean()), 2),
        "ball_carrier_degree": int(bc["degree"].iloc[0]) if len(bc) else None,
        "ball_carrier_isolation": float(bc["isolation_score"].iloc[0]) if len(bc) else None,
        "most_central_player": str(
            metrics["betweenness_centrality"].idxmax()
        ),
    }
