"""Validate aggregate exact-overlap receipts; no raw data or scientific admission."""
import argparse
import json
from pathlib import Path

EXPECTED = {
    "battery_dataset1.tar.gz": 217,
    "battery_dataset2.tar.gz": 198,
}
SOURCES = {
    "battery_brand1.tar.gz": (198, 476739),
    "battery_brand2.tar.gz": (49, 194245),
    "battery_brand3.tar.gz": (100, 29598),
}
FALSE_FLAGS = ("physical_independence_verified", "independent_ev_validation",
               "label_values_used", "scientific_acceptance")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def integer(n, low, high=None):
    return type(n) is int and n >= low and (high is None or n <= high)


def no_duplicates(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def validate(receipt, name):
    require(type(receipt) is dict and receipt.get("status") == "EXACT_SCREEN_ONLY", "wrong receipt status")
    require(receipt.get("candidate") == name and name in EXPECTED, "wrong candidate")
    count = EXPECTED[name]
    require(receipt.get("candidate_released_ids") == count, "candidate ID inventory")
    snippets = receipt.get("candidate_snippets")
    require(integer(snippets, count), "candidate snippet inventory")
    if name == "battery_dataset2.tar.gz":
        require(snippets == 472829, "dataset2 historical snippet count")
    require(all(receipt.get(key) is False for key in FALSE_FLAGS), "incorrect acceptance/label flags")
    rows = receipt.get("sources")
    require(type(rows) is list and len(rows) == len(SOURCES), "source inventory")
    seen, hits = set(), []
    for row in rows:
        require(type(row) is dict, "invalid source row")
        source = row.get("source")
        require(source in SOURCES and source not in seen, "missing/duplicate source")
        seen.add(source)
        ids, n = SOURCES[source]
        require(row.get("released_ids") == ids and row.get("scanned_snippets") == n, "source coverage mismatch")
        c, p, w = (row.get("candidate_ids_with_reuse"), row.get("exact_reuse_pairs"),
                   row.get("matching_window_pair_occurrences"))
        require(integer(c, 0, count) and integer(p, c, min(ids*c, n*count)) and integer(w, p, n*count), "invalid overlap counts")
        require((c == 0) == (p == 0) == (w == 0), "inconsistent zero overlap counts")
        hits.append(c)
    any_hits = receipt.get("candidate_ids_with_any_exact_reuse")
    no_hits = receipt.get("candidate_ids_without_exact_reuse")
    require(integer(any_hits, max(hits), min(count, sum(hits))) and integer(no_hits, 0, count)
            and any_hits + no_hits == count, "invalid union of candidate matches")
    return receipt


def combine(first, second):
    rows = [validate(first, "battery_dataset1.tar.gz"), validate(second, "battery_dataset2.tar.gz")]
    return {
        "status": "EXACT_RECEIPTS_STRUCTURALLY_VALID",
        "candidate_released_ids": 415,
        "nc2023_released_ids_per_screen": 347,
        "nc2023_snippets_per_screen": 700582,
        "candidate_archive_ids_with_exact_reuse": sum(r["candidate_ids_with_any_exact_reuse"] for r in rows),
        "candidate_archive_ids_without_exact_reuse": sum(r["candidate_ids_without_exact_reuse"] for r in rows),
        "receipts": rows,
        "cross_candidate_independence_verified": False,
        "physical_independence_verified": False,
        "independent_ev_validation": False,
        "scientific_acceptance": False,
    }


def read(path):
    require(path.is_file() and path.stat().st_size <= 65536, "missing or oversized receipt")
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=no_duplicates)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--dataset1", type=Path, required=True)
    p.add_argument("--dataset2", type=Path, required=True)
    a = p.parse_args()
    print(json.dumps(combine(read(a.dataset1), read(a.dataset2)), indent=2, allow_nan=False))
