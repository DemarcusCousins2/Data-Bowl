# src/databowl — package guide

The `databowl` package is the analysis engine.  It is importable after
`pip install -e .` (or via the project venv).

| Module | What it does |
|--------|-------------|
| `loader.py` | Reads an NFL tracking CSV or generates a synthetic demo frame. |
| `graph.py` | Builds a `ProximityGraph` — sparse adjacency matrix + node metadata — from one frame. |
| `analysis.py` | Computes per-player metrics (degree, centrality, isolation, components). |
| `plot.py` | Draws the graph overlaid on a football field and saves a PNG. |

## Quick import example

```python
from src.databowl import loader, graph, analysis, plot

frame = loader.make_synthetic_frame()          # or loader.load_tracking_csv("data/tracking.csv")
pg    = graph.build_proximity_graph(frame)
metrics = analysis.compute_metrics(pg)
fig   = plot.plot_proximity_graph(pg, output_path="my_graph.png")
```

## Extending the package

- To add a new metric, add a column in `analysis.compute_metrics()` and update `summarise()`.
- To support multi-frame analysis (animated gif, time series), iterate over unique `frameId`
  values in the DataFrame and call `build_proximity_graph` once per frame.
