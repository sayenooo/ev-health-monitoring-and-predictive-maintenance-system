"""Isolated pandas/NumPy compatibility probe; no warning suppression."""
import json
import sys
import warnings
import numpy as np
import pandas as pd

def main():
    start = pd.Timestamp("2022-11-21T08:43:20")
    cases = [
        ("seconds_keyword", lambda: pd.Timedelta(seconds=10), 10_000_000_000),
        ("minutes_keyword", lambda: pd.Timedelta(minutes=3), 180_000_000_000),
        ("nanoseconds_keyword", lambda: pd.Timedelta(nanoseconds=64), 64),
        ("seconds_explicit_unit", lambda: pd.Timedelta(10, unit="s"), 10_000_000_000),
        ("numpy_seconds", lambda: pd.Timedelta(np.timedelta64(10, "s")), 10_000_000_000),
    ]
    results = []
    for name, fn, expected in cases:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            delta = fn()
            actual = (start + delta - start).value
        assert actual == expected, (name, actual, expected)
        results.append(dict(case=name, nanoseconds=actual,
                            warnings=[dict(category=w.category.__name__, message=str(w.message)) for w in caught]))
    print(json.dumps(dict(python=sys.version.split()[0], numpy=np.__version__,
                          pandas=pd.__version__, results=results, numeric_parity=True), sort_keys=True))

if __name__ == "__main__":
    main()
