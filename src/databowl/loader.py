"""Load NFL tracking data from CSV, or generate a synthetic frame for demos/tests.

Two formats are supported:

  Legacy (pre-2027):
    Single CSV with columns: nflId, displayName, x, y, team, [frameId], [event]
    Load with load_tracking_csv().

  2027 competition:
    Separate files -- game_tracking_*.csv (nfl_id, x, y, time ...), players.csv
    (nfl_id, display_name), player_play.csv (nfl_id, team_abbr, ...).
    Load one play with load_2027_play().
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

REQUIRED_COLS = {"nflId", "x", "y", "team", "displayName"}

# Columns expected in the 2027 game-tracking CSV.
TRACKING_2027_REQUIRED = {"game_id", "play_id", "nfl_id", "time", "x", "y"}

FIELD_WIDTH = 53.3   # yards
FIELD_LENGTH = 120.0  # yards


# ---------------------------------------------------------------------------
# Legacy loader
# ---------------------------------------------------------------------------

def load_tracking_csv(path: str | Path) -> pd.DataFrame:
    """Return a DataFrame from a legacy NFL tracking CSV.

    Expected columns: nflId, displayName, x, y, team, (optional) frameId, event.
    Raises ValueError for missing required columns.
    """
    df = pd.read_csv(path)
    missing = REQUIRED_COLS - set(df.columns)
    if missing:
        raise ValueError(f"Tracking CSV missing required columns: {missing}")
    return df


# ---------------------------------------------------------------------------
# 2027 competition loader
# ---------------------------------------------------------------------------

def load_2027_play(
    tracking_path: str | Path,
    players_path: str | Path,
    player_play_path: str | Path,
    game_id: int,
    play_id: int,
    time: str | None = None,
) -> pd.DataFrame:
    """Load one frame from the 2027 game-tracking files and return the standard schema.

    Joins the three source files, selects one timestamp (defaults to ball_snap),
    and returns a DataFrame with columns: nflId, displayName, x, y, team,
    is_ball_carrier.

    Args:
        tracking_path: Path to a game_tracking_*.csv file.
        players_path:  Path to players.csv.
        player_play_path: Path to player_play.csv.
        game_id:  Integer game identifier.
        play_id:  Integer play identifier within the game.
        time:     ISO-8601 timestamp string to use as the frame.  When None the
                  ball_snap timestamp is used; falls back to the timestamp with
                  the most players if no snap is recorded.

    Returns:
        DataFrame in the standard schema accepted by build_proximity_graph().

    Raises:
        ValueError: If no rows match game_id + play_id, or the required columns
                    are missing from the source files.
    """
    tracking_path = Path(tracking_path)
    players_path = Path(players_path)
    player_play_path = Path(player_play_path)

    tracking = pd.read_csv(tracking_path)
    _check_2027_cols(tracking, tracking_path)

    play_rows = tracking[
        (tracking["game_id"] == game_id) & (tracking["play_id"] == play_id)
    ]
    if play_rows.empty:
        raise ValueError(
            f"No tracking rows found for game_id={game_id}, play_id={play_id} "
            f"in {tracking_path}"
        )

    frame_time = _pick_frame_time(play_rows, time)
    frame = play_rows[play_rows["time"] == frame_time].copy()
    if frame.empty:
        raise ValueError(
            f"No tracking rows at time={frame_time!r} for "
            f"game_id={game_id}, play_id={play_id} in {tracking_path}"
        )

    players_df = pd.read_csv(players_path, usecols=["nfl_id", "display_name"])
    frame = frame.merge(players_df, on="nfl_id", how="left")

    pp_df = pd.read_csv(
        player_play_path,
        usecols=["game_id", "play_id", "nfl_id", "team_abbr"],
    )
    pp_play = (
        pp_df[(pp_df["game_id"] == game_id) & (pp_df["play_id"] == play_id)]
        .drop_duplicates(subset=["nfl_id"])
    )
    frame = frame.merge(pp_play[["nfl_id", "team_abbr"]], on="nfl_id", how="left")

    result = frame[["nfl_id", "display_name", "x", "y", "team_abbr"]].copy()
    result.columns = pd.Index(["nflId", "displayName", "x", "y", "team"])
    result["is_ball_carrier"] = False
    result["displayName"] = result["displayName"].fillna(result["nflId"].astype(str))
    result["team"] = result["team"].fillna("unknown")

    return result.reset_index(drop=True)


def _pick_frame_time(play_rows: pd.DataFrame, requested: str | None) -> str:
    """Return the timestamp to use as the analysis frame."""
    if requested is not None:
        return requested

    # Prefer ball_snap so the graph captures the pre-snap formation.
    snap_rows = play_rows[play_rows["event"] == "ball_snap"]
    if not snap_rows.empty:
        return snap_rows["time"].iloc[0]

    # Fall back to the timestamp with the most tracked players.
    return play_rows.groupby("time")["nfl_id"].count().idxmax()


def _check_2027_cols(df: pd.DataFrame, path: Path) -> None:
    missing = TRACKING_2027_REQUIRED - set(df.columns)
    if missing:
        raise ValueError(
            f"2027 tracking CSV {path} is missing required columns: {missing}"
        )


# ---------------------------------------------------------------------------
# Synthetic frame generator (tests and demos)
# ---------------------------------------------------------------------------

def make_synthetic_frame(
    n_offense: int = 11,
    n_defense: int = 11,
    *,
    ball_carrier_id: int = 1,
    rng: np.random.Generator | None = None,
) -> pd.DataFrame:
    """Return a synthetic single-frame tracking DataFrame for testing and demos.

    Offense clusters near midfield; defense is spread downfield.
    Player 1 (offense) is the designated ball carrier.
    """
    if rng is None:
        rng = np.random.default_rng(42)

    n_total = n_offense + n_defense
    nfl_ids = list(range(1, n_total + 1))
    names = [f"OFF_{i}" for i in range(1, n_offense + 1)] + [
        f"DEF_{i}" for i in range(1, n_defense + 1)
    ]
    teams = ["offense"] * n_offense + ["defense"] * n_defense

    # Offense clusters around (40, 26); defense around (50, 26)
    off_x = rng.normal(40, 3, n_offense).clip(0, FIELD_LENGTH)
    off_y = rng.normal(26, 4, n_offense).clip(0, FIELD_WIDTH)
    def_x = rng.normal(50, 4, n_defense).clip(0, FIELD_LENGTH)
    def_y = rng.normal(26, 5, n_defense).clip(0, FIELD_WIDTH)

    xs = np.concatenate([off_x, def_x])
    ys = np.concatenate([off_y, def_y])

    is_ball_carrier = [nid == ball_carrier_id for nid in nfl_ids]
    return pd.DataFrame(
        {
            "nflId": nfl_ids,
            "displayName": names,
            "x": xs,
            "y": ys,
            "team": teams,
            "is_ball_carrier": is_ball_carrier,
        }
    )
