"""Visualise a player-proximity graph overlaid on a football field."""

from __future__ import annotations

from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np

from .graph import ProximityGraph

TEAM_COLORS = {"offense": "#1f77b4", "defense": "#d62728", "football": "#bcbd22"}
FIELD_LENGTH = 120.0
FIELD_WIDTH = 53.3


def _draw_field(ax: plt.Axes) -> None:
    ax.set_facecolor("#4a7c59")
    for yard_line in range(0, int(FIELD_LENGTH) + 1, 10):
        ax.axvline(yard_line, color="white", linewidth=0.5, alpha=0.4)
    ax.set_xlim(0, FIELD_LENGTH)
    ax.set_ylim(0, FIELD_WIDTH)
    ax.set_aspect("equal")
    ax.set_xlabel("Yard line")
    ax.set_ylabel("Width (yards)")


def plot_proximity_graph(
    pg: ProximityGraph,
    output_path: str | Path | None = None,
    title: str = "Player Proximity Graph",
) -> plt.Figure:
    """Draw the proximity graph on a football field.

    Nodes are players; edges connect players within the proximity threshold.
    Edge opacity scales with closeness (thinner line = farther apart).
    Ball carrier shown with a star marker.

    Args:
        pg: A built ProximityGraph.
        output_path: If given, save the figure here as PNG.
        title: Plot title.

    Returns:
        The matplotlib Figure (caller can close or further annotate it).
    """
    fig, ax = plt.subplots(figsize=(14, 6))
    _draw_field(ax)

    id_to_idx = {int(nid): i for i, nid in enumerate(pg.node_ids)}

    # --- Draw edges ---
    import scipy.sparse as sp

    cx = sp.coo_matrix(pg.adj)
    max_dist = pg.threshold if pg.threshold > 0 else 1.0
    seen_pairs: set[tuple[int, int]] = set()

    for i_idx, j_idx, dist in zip(cx.row, cx.col, cx.data):
        pair = (min(i_idx, j_idx), max(i_idx, j_idx))
        if pair in seen_pairs:
            continue
        seen_pairs.add(pair)

        ni = int(pg.node_ids[i_idx])
        nj = int(pg.node_ids[j_idx])
        xi, yi = pg.node_attrs[ni]["x"], pg.node_attrs[ni]["y"]
        xj, yj = pg.node_attrs[nj]["x"], pg.node_attrs[nj]["y"]
        alpha = max(0.1, 1.0 - dist / max_dist)
        ax.plot([xi, xj], [yi, yj], color="white", linewidth=0.8, alpha=alpha)

    # --- Draw nodes ---
    for nfl_id, attrs in pg.node_attrs.items():
        color = TEAM_COLORS.get(attrs["team"], "grey")
        marker = "*" if attrs.get("is_ball_carrier") else "o"
        size = 180 if attrs.get("is_ball_carrier") else 80
        ax.scatter(attrs["x"], attrs["y"], c=color, s=size, marker=marker,
                   edgecolors="white", linewidths=0.5, zorder=3)
        ax.text(attrs["x"], attrs["y"] + 0.8, attrs["name"],
                fontsize=5, ha="center", color="white", zorder=4)

    # --- Legend ---
    legend_handles = [
        mpatches.Patch(color=TEAM_COLORS["offense"], label="Offense"),
        mpatches.Patch(color=TEAM_COLORS["defense"], label="Defense"),
        plt.Line2D([0], [0], marker="*", color="w", markerfacecolor="yellow",
                   markersize=10, label="Ball carrier", linestyle="None"),
    ]
    ax.legend(handles=legend_handles, loc="upper right", fontsize=8,
              facecolor="#2a2a2a", labelcolor="white")

    ax.set_title(title, color="white", pad=8)
    fig.patch.set_facecolor("#2a2a2a")
    ax.tick_params(colors="white")
    ax.spines[:].set_color("white")
    ax.xaxis.label.set_color("white")
    ax.yaxis.label.set_color("white")

    if output_path is not None:
        fig.savefig(output_path, dpi=150, bbox_inches="tight")

    return fig
