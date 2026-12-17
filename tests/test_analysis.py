"""Tests for databowl.analysis."""

import pandas as pd
import pytest

from src.databowl.graph import build_proximity_graph
from src.databowl.analysis import compute_metrics, summarise
from src.databowl.loader import make_synthetic_frame


class TestComputeMetrics:
    def test_returns_dataframe(self):
        df = make_synthetic_frame()
        pg = build_proximity_graph(df)
        metrics = compute_metrics(pg)
        assert isinstance(metrics, pd.DataFrame)

    def test_one_row_per_player(self):
        df = make_synthetic_frame(n_offense=5, n_defense=5)
        pg = build_proximity_graph(df)
        metrics = compute_metrics(pg)
        assert len(metrics) == 10

    def test_degree_centrality_in_range(self):
        df = make_synthetic_frame()
        pg = build_proximity_graph(df)
        metrics = compute_metrics(pg)
        assert metrics["degree_centrality"].between(0, 1).all()

    def test_ball_carrier_has_isolation_score(self):
        df = make_synthetic_frame()
        pg = build_proximity_graph(df)
        metrics = compute_metrics(pg)
        bc = metrics[metrics["is_ball_carrier"]]
        assert len(bc) == 1
        assert bc["isolation_score"].notna().all()

    def test_non_ball_carrier_isolation_null(self):
        df = make_synthetic_frame()
        pg = build_proximity_graph(df)
        metrics = compute_metrics(pg)
        non_bc = metrics[~metrics["is_ball_carrier"]]
        assert non_bc["isolation_score"].isna().all()

    def test_component_column_present(self):
        df = make_synthetic_frame()
        pg = build_proximity_graph(df)
        metrics = compute_metrics(pg)
        assert "component" in metrics.columns

    def test_fully_isolated_players_in_own_component(self):
        # Place two players 20 yards apart — no edges, each own component
        import pandas as pd
        isolated = pd.DataFrame(
            {
                "nflId": [1, 2],
                "displayName": ["A", "B"],
                "x": [10.0, 30.0],
                "y": [26.0, 26.0],
                "team": ["offense", "defense"],
                "is_ball_carrier": [True, False],
            }
        )
        pg = build_proximity_graph(isolated, proximity_threshold=5.0)
        metrics = compute_metrics(pg)
        assert metrics["n_components"].iloc[0] == 2


class TestSummarise:
    def test_summary_keys(self):
        df = make_synthetic_frame()
        pg = build_proximity_graph(df)
        metrics = compute_metrics(pg)
        summary = summarise(metrics)
        expected_keys = {
            "n_players", "n_components", "mean_degree",
            "ball_carrier_degree", "ball_carrier_isolation", "most_central_player",
        }
        assert expected_keys <= set(summary.keys())

    def test_ball_carrier_isolation_between_0_and_1(self):
        df = make_synthetic_frame()
        pg = build_proximity_graph(df)
        metrics = compute_metrics(pg)
        summary = summarise(metrics)
        iso = summary["ball_carrier_isolation"]
        assert 0.0 <= iso <= 1.0
