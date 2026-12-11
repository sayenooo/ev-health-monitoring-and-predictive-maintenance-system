"""Audit the exact user-supplied EVBattery dataset2 archive without using outcomes.

Only the SHA-pinned file is accepted. The legacy NumPy pickle reader restricts
globals and refuses persistent storage. This is NOT a general safe pickle
sandbox. Use a disposable offline environment and never substitute a file.
The separate label CSV is skipped; embedded metadata is decoded but only
car and charge_segment are accessed. No identifiers or labels are exported.
"""
import argparse
import codecs
import collections
import hashlib
import io
import json
import pickle
import tarfile
from pathlib import Path
import numpy as np

EXPECTED = "265e3a7b6cedcd8a6c1844c20c9e69f0de7dcdee07f10816c29479791366107f"
SIZE = 418251471
ALLOWED = {
    ("numpy.core.multiarray", "_reconstruct"): np.core.multiarray._reconstruct,
    ("numpy.core.multiarray", "scalar"): np.core.multiarray.scalar,
    ("numpy", "ndarray"): np.ndarray, ("numpy", "dtype"): np.dtype,
    ("_codecs", "encode"): codecs.encode,
    ("collections", "OrderedDict"): collections.OrderedDict,
}

class Restricted(pickle.Unpickler):
    def find_class(self, module, name):
        if (module, name) not in ALLOWED:
            raise pickle.UnpicklingError("unexpected global")
        return ALLOWED[module, name]

    def persistent_load(self, pid):
        raise pickle.UnpicklingError("unexpected storage")


def decode(raw):
    stream = io.BytesIO(raw)
    for _ in range(3):
        Restricted(stream).load()
    arr, meta = Restricted(stream).load()
    if not isinstance(arr, np.ndarray) or arr.shape != (128, 8) or arr.dtype.kind != "f":
        raise ValueError("unexpected array shape/dtype")
    return arr, int(meta["car"]), int(meta["charge_segment"])


def audit(path):
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(4 * 1024 * 1024), b""):
            digest.update(block)
    if path.stat().st_size != SIZE or digest.hexdigest() != EXPECTED:
        raise ValueError("archive does not match pinned user-supplied bytes")
    counts = collections.Counter({k: 0 for k in (
        "snippets", "finite", "clock_0_10_1270", "voltage_extrema_order",
        "temperature_extrema_order", "nonpositive_current", "zero_current_all")})
    cars, segments, fingerprints = set(), set(), set()
    low, high = np.full(8, np.inf), np.full(8, -np.inf)
    with tarfile.open(path, "r|gz") as archive:
        for member in archive:
            if not (member.isfile() and member.name.startswith("battery_dataset2/data/") and member.name.endswith(".pkl")):
                continue
            if member.size > 1024 * 1024:
                raise ValueError("unexpected member size")
            a, car, segment = decode(archive.extractfile(member).read())
            counts["snippets"] += 1
            cars.add(car)
            segments.add((car, segment))
            counts["finite"] += bool(np.isfinite(a).all())
            counts["clock_0_10_1270"] += bool(np.array_equal(a[:, 7], np.arange(128)*10))
            counts["voltage_extrema_order"] += bool((a[:, 3] >= a[:, 4]).all())
            counts["temperature_extrema_order"] += bool((a[:, 5] >= a[:, 6]).all())
            counts["nonpositive_current"] += bool((a[:, 1] <= 0).all())
            counts["zero_current_all"] += bool((a[:, 1] == 0).all())
            low = np.minimum(low, a.min(axis=0))
            high = np.maximum(high, a.max(axis=0))
            fingerprints.add(hashlib.sha256(np.asarray(a, dtype="<f8").tobytes()).digest())
    if not counts["snippets"]:
        raise ValueError("empty archive")
    return dict(archive_sha256=EXPECTED, archive_bytes=SIZE, counts=dict(counts),
                released_vehicle_ids=len(cars), vehicle_segment_pairs=len(segments),
                distinct_array_hashes=len(fingerprints), minimum=low.tolist(), maximum=high.tolist(),
                separate_label_csv_read=False, embedded_label_values_used=False,
                physical_independence_verified=False, scientific_acceptance=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.archive), indent=2, allow_nan=False))
