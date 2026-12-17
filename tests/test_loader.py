"""Tests for databowl.loader."""

import numpy as np
import pandas as pd
import pytest

from src.databowl.loader import make_synthetic_frame, load_tracking_csv, REQUIRED_COLS


class TestMakeSyntheticFrame:
    def test_default_shape(self):
        df = make_synthetic_frame()
        assert len(df) == 22

    def test_required_columns_present(self):
        df = make_synthetic_frame()
        assert REQUIRED_COLS <= set(df.columns)

    def test_team_counts(self):
        df = make_synthetic_frame(n_offense=5, n_defense=7)
        assert (df["team"] == "offense").sum() == 5
        assert (df["team"] == "defense").sum() == 7

    def test_ball_carrier_exactly_one(self):
        df = make_synthetic_frame()
        assert df["is_ball_carrier"].sum() == 1

    def test_ball_carrier_id_respected(self):
        df = make_synthetic_frame(ball_carrier_id=3)
        assert df.loc[df["nflId"] == 3, "is_ball_carrier"].iloc[0]
        assert not df.loc[df["nflId"] == 1, "is_ball_carrier"].iloc[0]

    def test_coordinates_in_field_bounds(self):
        df = make_synthetic_frame(rng=np.random.default_rng(0))
        assert df["x"].between(0, 120).all()
        assert df["y"].between(0, 53.3).all()

    def test_reproducibility(self):
        rng = np.random.default_rng(99)
        df1 = make_synthetic_frame(rng=rng)
        rng = np.random.default_rng(99)
        df2 = make_synthetic_frame(rng=rng)
        pd.testing.assert_frame_equal(df1, df2)


class TestLoadTrackingCsv:
    def test_missing_columns_raises(self, tmp_path):
        bad = pd.DataFrame({"nflId": [1], "x": [40.0]})
        p = tmp_path / "bad.csv"
        bad.to_csv(p, index=False)
        with pytest.raises(ValueError, match="missing required columns"):
            load_tracking_csv(p)

    def test_valid_csv_loads(self, tmp_path):
        df = make_synthetic_frame()
        p = tmp_path / "tracking.csv"
        df.to_csv(p, index=False)
        loaded = load_tracking_csv(p)
        assert len(loaded) == len(df)
