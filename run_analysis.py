"""Entry point: build a proximity graph and print metrics.

Usage:
    python run_analysis.py                        # synthetic demo frame
    python run_analysis.py data/tracking.csv      # real NFL tracking CSV

The script uses a single frame.  For a multi-frame CSV pass --frame <frameId>.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # headless — no display required

from src.databowl import loader, graph, analysis, plot


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="NFL proximity graph analysis")
    parser.add_argument("csv", nargs="?", help="Path to NFL tracking CSV (optional)")
    parser.add_argument("--frame", type=int, default=None,
                        help="frameId to extract from the CSV")
    parser.add_argument("--threshold", type=float, default=graph.DEFAULT_THRESHOLD,
                        help="Proximity threshold in yards (default 5)")
    parser.add_argument("--output", default="proximity_graph.png",
                        help="Output PNG path (default proximity_graph.png)")
    args = parser.parse_args(argv)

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
        print("No CSV supplied — using synthetic demo frame.")
        df = loader.make_synthetic_frame()
        frame_label = "synthetic demo"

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
    plot.plot_proximity_graph(pg, output_path=out_path, title=f"Proximity graph — {frame_label}")
    print(f"\nPlot saved → {out_path}")


if __name__ == "__main__":
    main()
