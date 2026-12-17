"""Tests for databowl.graph."""

import numpy as np
import pandas as pd
import pytest
import scipy.sparse as sp

from src.databowl.graph import build_proximity_graph, DEFAULT_THRESHOLD, ProximityGraph
from src.databowl.loader import make_synthetic_frame


def _two_player_frame(x1, y1, x2, y2) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "nflId": [1, 2],
            "displayName": ["A", "B"],
            "x": [x1, x2],
            "y": [y1, y2],
            "team": ["offense", "defense"],
            "is_ball_carrier": [True, False],
        }
    )


class TestBuildProximityGraph:
    def test_returns_proximity_graph(self):
        df = make_synthetic_frame()
        pg = build_proximity_graph(df)
        assert isinstance(pg, ProximityGraph)

    def test_node_count_matches_players(self):
        df = make_synthetic_frame(n_offense=5, n_defense=5)
        pg = build_proximity_graph(df)
        assert pg.n_nodes() == 10

    def test_close_players_connected(self):
        # Two players 2 yards apart — should be connected with threshold=5
        df = _two_player_frame(40.0, 26.0, 42.0, 26.0)
        pg = build_proximity_graph(df, proximity_threshold=5.0)
        assert pg.n_edges() > 0

    def test_far_players_not_connected(self):
        # Two players 10 yards apart — should NOT be connected with threshold=5
        df = _two_player_frame(40.0, 26.0, 50.0, 26.0)
        pg = build_proximity_graph(df, proximity_threshold=5.0)
        assert pg.n_edges() == 0

    def test_edge_weight_is_distance(self):
        df = _two_player_frame(40.0, 26.0, 43.0, 30.0)  # dist = 5.0
        pg = build_proximity_graph(df, proximity_threshold=6.0)
        assert pg.n_edges() > 0
        # Retrieve weight from sparse matrix
        cx = sp.coo_matrix(pg.adj)
        weights = cx.data
        expected_dist = np.sqrt((43.0 - 40.0) ** 2 + (30.0 - 26.0) ** 2)
        assert all(abs(w - expected_dist) < 1e-9 for w in weights)

    def test_adjacency_is_symmetric(self):
        df = make_synthetic_frame()
        pg = build_proximity_graph(df)
        diff = pg.adj - pg.adj.T
        assert diff.nnz == 0 or abs(diff).max() < 1e-10

    def test_node_attrs_contain_team(self):
        df = make_synthetic_frame()
        pg = build_proximity_graph(df)
        for attrs in pg.node_attrs.values():
            assert "team" in attrs
            assert attrs["team"] in ("offense", "defense")

    def test_threshold_stored(self):
        df = make_synthetic_frame()
        pg = build_proximity_graph(df, proximity_threshold=7.5)
        assert pg.threshold == 7.5

    def test_empty_frame_raises(self):
        empty = pd.DataFrame(columns=["nflId", "x", "y", "team", "displayName"])
        # Should not crash — zero nodes, zero edges
        pg = build_proximity_graph(empty)
        assert pg.n_nodes() == 0

    def test_nx_graph_node_count_matches(self):
        df = make_synthetic_frame()
        pg = build_proximity_graph(df)
        assert pg.nx_graph.number_of_nodes() == pg.n_nodes()
