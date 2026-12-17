# tests/ — test suite guide

Tests are written with **pytest** and use only small synthetic frames — no data
download required.

## Running tests

```bash
# From the repo root (venv activated):
pytest                        # all tests, verbose
pytest --cov=src/databowl     # with line-level coverage
pytest tests/test_graph.py    # single file
```

## Test files

| File | What it covers |
|------|---------------|
| `test_loader.py` | CSV loading, synthetic frame shape, reproducibility. |
| `test_graph.py` | Proximity graph construction: edge creation, weights, symmetry, threshold. |
| `test_analysis.py` | Metric correctness: centrality ranges, isolation score, component count. |

## Adding tests

Each test class name mirrors the function it tests (e.g. `TestBuildProximityGraph`).
Use `_two_player_frame(x1, y1, x2, y2)` from `test_graph.py` to create minimal
two-player fixtures when you only need to test edge logic.
