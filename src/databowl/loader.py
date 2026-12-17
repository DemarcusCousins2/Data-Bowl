"""Load NFL tracking data from CSV, or generate a synthetic frame for demos/tests."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

REQUIRED_COLS = {"nflId", "x", "y", "team", "displayName"}

FIELD_WIDTH = 53.3   # yards
FIELD_LENGTH = 120.0  # yards


def load_tracking_csv(path: str | Path) -> pd.DataFrame:
    """Return a DataFrame from an NFL tracking CSV.

    Expected columns: nflId, displayName, x, y, team, (optional) frameId, event.
    Raises ValueError for missing required columns.
    """
    df = pd.read_csv(path)
    missing = REQUIRED_COLS - set(df.columns)
    if missing:
        raise ValueError(f"Tracking CSV missing required columns: {missing}")
    return df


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
