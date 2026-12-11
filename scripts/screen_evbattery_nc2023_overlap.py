"""Label-blind exact six-channel reuse screen for EVBattery against NC2023.

Requires all five original archives and a disposable offline environment.
The existing restricted NumPy reader is not a general-purpose security sandbox.
No label files, raw features, fingerprints, or vehicle IDs are exported.
No exact match is NOT evidence of independent physical vehicles.
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path, PurePosixPath
import sys
import tarfile

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "components/battery/ev_validation/scripts"))
from restricted_source_reader import load

CANDIDATES = {
    "battery_dataset1.tar.gz": (812110847, "bf56f38ef1f0c96bb184f085f261f72092d16366c5efb7264df55e68fba16be5"),
    "battery_dataset2.tar.gz": (418251471, "265e3a7b6cedcd8a6c1844c20c9e69f0de7dcdee07f10816c29479791366107f"),
}
EXPOSED = {
    "battery_brand1.tar.gz": (1191991306, "eed43833f20dc81f943512a639c2a1896f4000f1280972270807ec3b19adb0f6"),
    "battery_brand2.tar.gz": (236920600, "9fa79298743de34fb84f75286159ce3678717877034fea05c0306a13979bfb47"),
    "battery_brand3.tar.gz": (55469605, "afb5fb2a762cceb5627c112ed2d8d981590274e7f44239321d64384e317b4fd0"),
}

def verify(path, expected):
    size, sha = expected
    if path.stat().st_size != size:
        raise ValueError("size mismatch: " + path.name)
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(4 * 1024 * 1024), b""):
            digest.update(block)
    if digest.hexdigest() != sha:
        raise ValueError("SHA-256 mismatch: " + path.name)

def fingerprint(array):
    a = np.asarray(array)
    if a.shape != (128, 8) or a.dtype.kind != "f" or not np.isfinite(a).all():
        raise ValueError("invalid snippet")
    # Align with the repository's existing audit_release_overlap.py.
    # Ignore transformed time and ambiguous average/pack voltage.
    return hashlib.sha256(np.ascontiguousarray(a[:, 1:7], dtype="<f8").tobytes()).digest()

def is_snippet_member(member):
    # NC2023 may use flat or nested pickle paths, unlike EVBattery.
    parts = PurePosixPath(member.name).parts
    return (member.isfile() and member.name.endswith(".pkl")
            and parts[-1] != "column.pkl" and "label" not in parts)


def snippets(path):
    with tarfile.open(path, "r|gz") as t:
        for m in t:
            if not is_snippet_member(m):
                continue
            if m.size > 1024 * 1024:
                raise ValueError("unexpected member size")
            f = t.extractfile(m)
            a, meta = load(f.read())
            # No label values accessed; embedded metadata is deserialized.
            yield int(meta["car"]), fingerprint(a)

def screen(candidates_dir, exposed_dir, candidate):
    if candidate not in CANDIDATES:
        raise ValueError("unsupported candidate")
    cp = candidates_dir / candidate
    verify(cp, CANDIDATES[candidate])
    for name, expected in EXPOSED.items():
        verify(exposed_dir / name, expected)
    index = collections.defaultdict(set)
    candidate_ids = set()
    candidate_count = 0
    for car, h in snippets(cp):
        candidate_ids.add(car)
        index[h].add(car)
        candidate_count += 1
    expected_candidate_ids = {"battery_dataset1.tar.gz": 217, "battery_dataset2.tar.gz": 198}
    if len(candidate_ids) != expected_candidate_ids[candidate]:
        raise ValueError(f"unexpected candidate ID count: {len(candidate_ids)}; snippets={candidate_count}")
    exposed_counts = {"battery_brand1.tar.gz": 198, "battery_brand2.tar.gz": 49, "battery_brand3.tar.gz": 100}
    expected_source_snippets = {"battery_brand1.tar.gz": 476739, "battery_brand2.tar.gz": 194245, "battery_brand3.tar.gz": 29598}
    results = []
    all_hits = set()
    for name in EXPOSED:
        pairs = collections.Counter()
        seen = set()
        n = 0
        for car, h in snippets(exposed_dir / name):
            n += 1
            seen.add(car)
            for other in index.get(h, ()):
                pairs[(car, other)] += 1
        if len(seen) != exposed_counts[name] or n != expected_source_snippets[name]:
            raise ValueError(f"unexpected NC2023 inventory: {name}; IDs={len(seen)}/{exposed_counts[name]}; snippets={n}/{expected_source_snippets[name]}")
        hits = {b for a, b in pairs}
        all_hits.update(hits)
        results.append(dict(source=name, scanned_snippets=n, released_ids=len(seen),
                            exact_reuse_pairs=len(pairs), candidate_ids_with_reuse=len(hits),
                            matching_window_pair_occurrences=sum(pairs.values())))
    return dict(status="EXACT_SCREEN_ONLY", candidate=candidate,
                candidate_snippets=candidate_count, candidate_released_ids=len(candidate_ids),
                sources=results, candidate_ids_with_any_exact_reuse=len(all_hits),
                candidate_ids_without_exact_reuse=len(candidate_ids - all_hits),
                physical_independence_verified=False, independent_ev_validation=False,
                label_values_used=False, scientific_acceptance=False)

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--candidates-dir", type=Path, required=True)
    p.add_argument("--nc2023-dir", type=Path, required=True)
    p.add_argument("--candidate", choices=sorted(CANDIDATES), required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    if a.output.exists():
        raise ValueError("use a fresh receipt path")
    result = screen(a.candidates_dir, a.nc2023_dir, a.candidate)
    with a.output.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")
