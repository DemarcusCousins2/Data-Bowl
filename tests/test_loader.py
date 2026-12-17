"""Tests for databowl.loader."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.databowl.loader import (
    make_synthetic_frame,
    load_tracking_csv,
    load_2027_play,
    REQUIRED_COLS,
    TRACKING_2027_REQUIRED,
)


# ---------------------------------------------------------------------------
# Helpers -- synthetic 2027-format data using real 2027 column names.
# ---------------------------------------------------------------------------

def _make_tracking_2027(
    game_id: int = 1,
    play_id: int = 1,
    nfl_ids: list[int] | None = None,
    times: list[str] | None = None,
) -> pd.DataFrame:
    """Return a minimal synthetic game_tracking_*.csv DataFrame."""
    if nfl_ids is None:
        nfl_ids = [100, 200, 300]
    if times is None:
        times = ["2023-09-10T23:07:57.700", "2023-09-10T23:07:57.800"]

    rows = []
    for t in times:
        for nfl_id in nfl_ids:
            rows.append({
                "game_id": game_id,
                "play_id": play_id,
                "nfl_id": nfl_id,
                "time": t,
                "x": float(nfl_id % 50),
                "y": float((nfl_id * 3) % 53),
                "s": 1.5,
                "a": 0.2,
                "dis": 0.1,
                "o": 180.0,
                "dir": 90.0,
                "event": "ball_snap" if t == times[0] and nfl_id == nfl_ids[0] else np.nan,
            })
    return pd.DataFrame(rows)


def _make_players_2027(nfl_ids: list[int] | None = None) -> pd.DataFrame:
    """Return a minimal synthetic players.csv DataFrame."""
    if nfl_ids is None:
        nfl_ids = [100, 200, 300]
    return pd.DataFrame({
        "nfl_id": nfl_ids,
        "display_name": [f"Player_{i}" for i in nfl_ids],
    })


def _make_player_play_2027(
    game_id: int = 1,
    play_id: int = 1,
    nfl_ids: list[int] | None = None,
    teams: list[str] | None = None,
) -> pd.DataFrame:
    """Return a minimal synthetic player_play.csv DataFrame."""
    if nfl_ids is None:
        nfl_ids = [100, 200, 300]
    if teams is None:
        teams = ["GB", "GB", "CHI"]
    return pd.DataFrame({
        "game_id": [game_id] * len(nfl_ids),
        "play_id": [play_id] * len(nfl_ids),
        "nfl_id": nfl_ids,
        "team_abbr": teams,
    })


# ---------------------------------------------------------------------------
# make_synthetic_frame (unchanged legacy behaviour)
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# load_tracking_csv (unchanged legacy behaviour)
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# load_2027_play -- uses real 2027 column names throughout
# ---------------------------------------------------------------------------

class TestLoad2027Play:
    def _write_csvs(self, tmp_path, tracking, players, player_play):
        t_path = tmp_path / "tracking.csv"
        p_path = tmp_path / "players.csv"
        pp_path = tmp_path / "player_play.csv"
        tracking.to_csv(t_path, index=False)
        players.to_csv(p_path, index=False)
        player_play.to_csv(pp_path, index=False)
        return t_path, p_path, pp_path

    def test_returns_dataframe_with_standard_cols(self, tmp_path):
        tracking = _make_tracking_2027()
        players = _make_players_2027()
        pp = _make_player_play_2027()
        t, p, pp_p = self._write_csvs(tmp_path, tracking, players, pp)

        df = load_2027_play(t, p, pp_p, game_id=1, play_id=1)

        assert isinstance(df, pd.DataFrame)
        assert REQUIRED_COLS <= set(df.columns)
        assert "is_ball_carrier" in df.columns

    def test_one_row_per_player_at_snap(self, tmp_path):
        nfl_ids = [100, 200, 300]
        tracking = _make_tracking_2027(nfl_ids=nfl_ids)
        t, p, pp_p = self._write_csvs(
            tmp_path, tracking, _make_players_2027(nfl_ids), _make_player_play_2027(nfl_ids=nfl_ids)
        )
        df = load_2027_play(t, p, pp_p, game_id=1, play_id=1)
        assert len(df) == 3

    def test_display_names_populated(self, tmp_path):
        tracking = _make_tracking_2027()
        players = _make_players_2027()
        pp = _make_player_play_2027()
        t, p, pp_p = self._write_csvs(tmp_path, tracking, players, pp)

        df = load_2027_play(t, p, pp_p, game_id=1, play_id=1)
        assert df["displayName"].str.startswith("Player_").all()

    def test_team_column_from_player_play(self, tmp_path):
        nfl_ids = [100, 200, 300]
        teams = ["GB", "GB", "CHI"]
        tracking = _make_tracking_2027(nfl_ids=nfl_ids)
        t, p, pp_p = self._write_csvs(
            tmp_path,
            tracking,
            _make_players_2027(nfl_ids),
            _make_player_play_2027(nfl_ids=nfl_ids, teams=teams),
        )
        df = load_2027_play(t, p, pp_p, game_id=1, play_id=1)
        assert set(df["team"]) == {"GB", "CHI"}

    def test_specific_time_honoured(self, tmp_path):
        times = ["2023-09-10T23:07:57.700", "2023-09-10T23:07:57.800"]
        tracking = _make_tracking_2027(times=times)
        t, p, pp_p = self._write_csvs(
            tmp_path, tracking, _make_players_2027(), _make_player_play_2027()
        )
        df = load_2027_play(t, p, pp_p, game_id=1, play_id=1, time=times[1])
        assert len(df) == 3

    def test_missing_game_raises(self, tmp_path):
        tracking = _make_tracking_2027(game_id=1, play_id=1)
        t, p, pp_p = self._write_csvs(
            tmp_path, tracking, _make_players_2027(), _make_player_play_2027()
        )
        with pytest.raises(ValueError, match="No tracking rows"):
            load_2027_play(t, p, pp_p, game_id=99, play_id=1)

    def test_missing_tracking_col_raises(self, tmp_path):
        bad_tracking = pd.DataFrame({"game_id": [1], "play_id": [1], "nfl_id": [100]})
        t = tmp_path / "tracking.csv"
        bad_tracking.to_csv(t, index=False)
        p = tmp_path / "players.csv"
        _make_players_2027().to_csv(p, index=False)
        pp_p = tmp_path / "player_play.csv"
        _make_player_play_2027().to_csv(pp_p, index=False)
        with pytest.raises(ValueError, match="missing required columns"):
            load_2027_play(t, p, pp_p, game_id=1, play_id=1)

    def test_snap_time_selected_by_default(self, tmp_path):
        """When a ball_snap event exists, the snap timestamp is used."""
        # time[0] has ball_snap on player 100; time[1] does not
        times = ["2023-09-10T23:07:57.700", "2023-09-10T23:07:57.800"]
        nfl_ids = [100, 200]
        rows = []
        for i, t in enumerate(times):
            for nid in nfl_ids:
                rows.append({
                    "game_id": 1, "play_id": 1, "nfl_id": nid,
                    "time": t, "x": 40.0, "y": 26.0,
                    "s": 1.0, "a": 0.0, "dis": 0.0, "o": 0.0, "dir": 0.0,
                    "event": "ball_snap" if (t == times[0] and nid == 100) else np.nan,
                })
        tracking = pd.DataFrame(rows)
        players = _make_players_2027(nfl_ids)
        pp = _make_player_play_2027(nfl_ids=nfl_ids, teams=["GB", "CHI"])
        t_path = tmp_path / "tracking.csv"
        p_path = tmp_path / "players.csv"
        pp_path = tmp_path / "pp.csv"
        tracking.to_csv(t_path, index=False)
        players.to_csv(p_path, index=False)
        pp.to_csv(pp_path, index=False)

        df = load_2027_play(t_path, p_path, pp_path, game_id=1, play_id=1)
        assert set(df["nflId"].tolist()) == {100, 200}

    def test_fallback_to_most_populated_frame(self, tmp_path):
        """When no ball_snap, the timestamp with most players is used."""
        times = ["T1", "T2"]
        # T1 has 2 players, T2 has 1
        rows = [
            {"game_id": 1, "play_id": 1, "nfl_id": 100, "time": "T1",
             "x": 40.0, "y": 26.0, "s": 0.0, "a": 0.0, "dis": 0.0, "o": 0.0, "dir": 0.0, "event": np.nan},
            {"game_id": 1, "play_id": 1, "nfl_id": 200, "time": "T1",
             "x": 42.0, "y": 26.0, "s": 0.0, "a": 0.0, "dis": 0.0, "o": 0.0, "dir": 0.0, "event": np.nan},
            {"game_id": 1, "play_id": 1, "nfl_id": 100, "time": "T2",
             "x": 41.0, "y": 26.0, "s": 0.0, "a": 0.0, "dis": 0.0, "o": 0.0, "dir": 0.0, "event": np.nan},
        ]
        tracking = pd.DataFrame(rows)
        players = _make_players_2027([100, 200])
        pp = _make_player_play_2027(nfl_ids=[100, 200], teams=["GB", "CHI"])
        t_path = tmp_path / "tracking.csv"
        p_path = tmp_path / "players.csv"
        pp_path = tmp_path / "pp.csv"
        tracking.to_csv(t_path, index=False)
        players.to_csv(p_path, index=False)
        pp.to_csv(pp_path, index=False)

        df = load_2027_play(t_path, p_path, pp_path, game_id=1, play_id=1)
        assert len(df) == 2  # T1, not T2

    def test_missing_display_name_filled_with_id(self, tmp_path):
        """Players absent from players.csv get their nfl_id as display name."""
        tracking = _make_tracking_2027(nfl_ids=[100, 999])
        players = _make_players_2027(nfl_ids=[100])  # 999 not in players.csv
        pp = _make_player_play_2027(nfl_ids=[100, 999], teams=["GB", "CHI"])
        t, p, pp_p = self._write_csvs(tmp_path, tracking, players, pp)

        df = load_2027_play(t, p, pp_p, game_id=1, play_id=1)
        row_999 = df[df["nflId"] == 999]
        assert row_999["displayName"].iloc[0] == "999"

    def test_unknown_time_raises(self, tmp_path):
        """Supplying a time that matches no rows raises ValueError, not a silent empty df."""
        tracking = _make_tracking_2027()
        t, p, pp_p = self._write_csvs(
            tmp_path, tracking, _make_players_2027(), _make_player_play_2027()
        )
        with pytest.raises(ValueError, match="No tracking rows at time"):
            load_2027_play(t, p, pp_p, game_id=1, play_id=1, time="2099-01-01T00:00:00")

    def test_duplicate_player_play_rows_no_explosion(self, tmp_path):
        """Duplicate (game_id, play_id, nfl_id) rows in player_play.csv must not duplicate output rows."""
        tracking = _make_tracking_2027(nfl_ids=[100, 200])
        players = _make_players_2027(nfl_ids=[100, 200])
        # nfl_id=100 appears twice with different team_abbr -- only first should survive
        pp_dup = pd.DataFrame({
            "game_id": [1, 1, 1],
            "play_id": [1, 1, 1],
            "nfl_id": [100, 100, 200],
            "team_abbr": ["GB", "CHI", "CHI"],
        })
        t_path = tmp_path / "tracking.csv"
        p_path = tmp_path / "players.csv"
        pp_path = tmp_path / "pp.csv"
        tracking.to_csv(t_path, index=False)
        players.to_csv(p_path, index=False)
        pp_dup.to_csv(pp_path, index=False)

        df = load_2027_play(t_path, p_path, pp_path, game_id=1, play_id=1)
        assert len(df) == 2  # one row per player, not three

    def test_output_passable_to_build_proximity_graph(self, tmp_path):
        from src.databowl.graph import build_proximity_graph
        tracking = _make_tracking_2027()
        t, p, pp_p = self._write_csvs(
            tmp_path, tracking, _make_players_2027(), _make_player_play_2027()
        )
        df = load_2027_play(t, p, pp_p, game_id=1, play_id=1)
        pg = build_proximity_graph(df)
        assert pg.n_nodes() == 3
