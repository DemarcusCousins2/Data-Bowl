"""Entry point: build a proximity graph and print metrics.

Usage examples::

    # Synthetic demo (no data required):
    python run_analysis.py

    # Legacy tracking CSV (pre-2027 format):
    python run_analysis.py data/tracking.csv

    # 2027 competition files -- one specific play:
    python run_analysis.py --mode 2027 \\
        --tracking data/game_tracking_2023.csv \\
        --game-id 2023091008 --play-id 3745

    # 2027 with custom paths and a specific timestamp:
    python run_analysis.py --mode 2027 \\
        --tracking data/game_tracking_2023.csv \\
        --players data/players.csv \\
        --player-play data/player_play.csv \\
        --game-id 2023091008 --play-id 3745 \\
        --time "2023-09-10T23:07:57.700"
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # headless -- no display required

from src.databowl import loader, graph, analysis, plot


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="NFL proximity graph analysis")
    p.add_argument(
        "csv", nargs="?",
        help="Path to a legacy NFL tracking CSV (nflId/displayName/x/y/team columns).",
    )
    p.add_argument(
        "--mode", choices=["legacy", "2027"], default="legacy",
        help="Data format.  'legacy' uses a single CSV; '2027' joins three files.",
    )
    # 2027-specific arguments
    p.add_argument("--tracking", default=None,
                   help="[2027] Path to game_tracking_*.csv")
    p.add_argument("--players", default="data/players.csv",
                   help="[2027] Path to players.csv (default: data/players.csv)")
    p.add_argument("--player-play", default="data/player_play.csv",
                   help="[2027] Path to player_play.csv (default: data/player_play.csv)")
    p.add_argument("--game-id", type=int, default=None,
                   help="[2027] Integer game_id to analyse")
    p.add_argument("--play-id", type=int, default=None,
                   help="[2027] Integer play_id within the game")
    p.add_argument("--time", default=None,
                   help="[2027] ISO-8601 timestamp to use as the frame; "
                        "defaults to ball_snap")
    # shared arguments
    p.add_argument("--frame", type=int, default=None,
                   help="[legacy] frameId to extract from the CSV")
    p.add_argument("--threshold", type=float, default=graph.DEFAULT_THRESHOLD,
                   help="Proximity threshold in yards (default 5)")
    p.add_argument("--output", default="proximity_graph.png",
                   help="Output PNG path (default proximity_graph.png)")
    return p


def main(argv: list[str] | None = None) -> None:
    args = _build_parser().parse_args(argv)

    if args.mode == "2027":
        df, frame_label = _load_2027(args)
    else:
        df, frame_label = _load_legacy(args)

    pg = graph.build_proximity_graph(df, proximity_threshold=args.threshold)
    metrics = analysis.compute_metrics(pg)
    summary = analysis.summarise(metrics)

    print(f"\n=== Proximity Graph ({frame_label}, threshold={args.threshold} yds) ===")
    print(f"  Players     : {summary['n_players']}")
    print(f"  Components  : {summary['n_components']}")
    print(f"  Mean degree : {summary['mean_degree']}")
    if summary["ball_carrier_degree"] is not None:
        print(f"  Ball carrier degree     : {summary['ball_carrier_degree']}")
        print(f"  Ball carrier isolation  : {summary['ball_carrier_isolation']:.3f}  (1=fully isolated)")
    print(f"  Most central player (betweenness) : nflId={summary['most_central_player']}")

    print("\n--- Per-player metrics (top 10 by betweenness centrality) ---")
    top = metrics.sort_values("betweenness_centrality", ascending=False).head(10)
    print(top[["displayName", "team", "degree", "degree_centrality",
               "closeness_centrality", "betweenness_centrality"]].to_string())

    out_path = Path(args.output)
    plot.plot_proximity_graph(pg, output_path=out_path, title=f"Proximity graph -- {frame_label}")
    print(f"\nPlot saved -> {out_path}")


def _load_legacy(args: argparse.Namespace):
    if args.csv:
        csv_path = Path(args.csv)
        if not csv_path.exists():
            print(f"ERROR: {csv_path} not found.", file=sys.stderr)
            sys.exit(1)
        df = loader.load_tracking_csv(csv_path)
        if args.frame is not None:
            df = df[df["frameId"] == args.frame]
        frame_label = f"frame {args.frame}" if args.frame else "all frames"
    else:
        print("No CSV supplied -- using synthetic demo frame.")
        df = loader.make_synthetic_frame()
        frame_label = "synthetic demo"
    return df, frame_label


def _load_2027(args: argparse.Namespace):
    if not args.tracking:
        print("ERROR: --mode 2027 requires --tracking <path>.", file=sys.stderr)
        sys.exit(1)
    if args.game_id is None or args.play_id is None:
        print("ERROR: --mode 2027 requires --game-id and --play-id.", file=sys.stderr)
        sys.exit(1)
    df = loader.load_2027_play(
        tracking_path=args.tracking,
        players_path=args.players,
        player_play_path=args.player_play,
        game_id=args.game_id,
        play_id=args.play_id,
        time=args.time,
    )
    frame_label = (
        f"game {args.game_id} play {args.play_id}"
        + (f" @ {args.time}" if args.time else " @ ball_snap")
    )
    return df, frame_label


if __name__ == "__main__":
    main()
