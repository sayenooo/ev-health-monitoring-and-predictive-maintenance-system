"""Local sequential benchmark; no Render or field performance claims."""
import argparse
import json
import statistics
import time
import tracemalloc
from pathlib import Path
from numeric_runtime import load
from thermal_history import predict_history as thermal_predict
from charging_history import predict_history as charging_predict
from test_thermal_history import fixture, S


def measure(call, n):
    for _ in range(20):
        call()
    times = []
    for _ in range(n):
        t = time.perf_counter_ns()
        call()
        times.append((time.perf_counter_ns()-t)/1e6)
    times.sort()
    return dict(calls=n, p50_ms=round(statistics.median(times), 4),
                p95_ms=round(times[(95*n+99)//100-1], 4),
                max_ms=round(times[-1], 4))


def benchmark(thermal_path, charging_path, n):
    tracemalloc.start()
    t0 = time.perf_counter()
    thermal = load('thermal', thermal_path)
    charging = load('charging', charging_path)
    elapsed = time.perf_counter()-t0
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    rows = fixture()
    origin = dict(row_id=100, start='2021-08-01T12:00:00', **{
        k: next(iter(m)) for k,m in zip(charging['categorical'],charging['category_maps'])})
    record = dict(row_id=1,start='2021-08-01T10:00:00',end='2021-08-01T10:20:00',
                  reported_at='2021-08-01T11:00:00',technical=True,
                  **{'Charging Post ID':origin['Charging Post ID']})
    return dict(scope='local sequential in-process, synthetic histories, SHA-pinned exports',
                load_with_tracing_s=round(elapsed,4),
                retained_traced_python_mib=round(current/2**20,3),
                peak_traced_python_mib=round(peak/2**20,3),
                thermal=measure(lambda:thermal_predict(thermal,rows,S),n),
                charging=measure(lambda:charging_predict(charging,origin,[record],origin['start']),n),
                public_deployment_verified=False, field_validated=False)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('thermal',type=Path);p.add_argument('charging',type=Path)
    p.add_argument('--calls',type=int,default=1000)
    a=p.parse_args()
    if not 1<=a.calls<=100000:p.error('calls must be 1..100000')
    print(json.dumps(benchmark(a.thermal,a.charging,a.calls),indent=2))
