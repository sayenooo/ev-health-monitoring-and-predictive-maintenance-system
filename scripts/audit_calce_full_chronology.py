"""Audit observed CALCE workbook chronology after exact duplicate removal.

No historical data is modified. Exact table equality is checked before dropping
a redundant representation. A timeline is scoped to each cell, not field proof.
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import zipfile
import pandas as pd
from audit_calce_primary_capacity import sha_file, MAX_WORKBOOK, MAX_TOTAL
from audit_calce_duplicate_content import read_table, table_digest

PINS = {
  33: ("ce375e3826e840ff0986ceade0d324ba6515f0446697c947353aca097f232505", 23),
  34: ("229dcdc836f140f746c26316569c357b346994fddd3be1223b1e457805c484b4", 23),
  35: ("84d88cb98a43c02049f16c78806a78ec19084776ea5df8a4b7c2f8f7ba4589e5", 25),
  36: ("2e674f58bb6dc005c73bef10e87edbbd97afd041dde77a1d461a3c4ecac1b027", 26),
  37: ("8ed8aecbcbea2bcb17f455923a974be01ea21d7389210e1912d177de5b6af4a5", 27),
  38: ("98787427c10478425efd4f54d823805724daff1d2fcbd822b3a2d7006a1051d8", 28),
}

def timeline(entries):
    ordered = sorted(entries, key=lambda x: (x["start"], x["name"]))
    overlaps, touches = [], []
    for i, a in enumerate(ordered):
        for b in ordered[i+1:]:
            if b["start"] > a["end"]:
                break
            item = [a["name"], b["name"]]
            (overlaps if b["start"] < a["end"] else touches).append(item)
    return overlaps, touches

def audit(path, cell):
    pin, count = PINS[cell]
    if sha_file(path) != pin:
        raise ValueError("archive differs from observed prior SHA-256")
    with zipfile.ZipFile(path) as z:
        members = sorted([m for m in z.infolist() if not m.is_dir() and
            Path(m.filename).suffix.lower() in (".xls", ".xlsx")], key=lambda m:m.filename)
        if len(members) != count or len({m.filename for m in members}) != count:
            raise ValueError("unexpected workbook inventory")
        if any(m.file_size > MAX_WORKBOOK for m in members) or sum(m.file_size for m in members) > MAX_TOTAL:
            raise ValueError("archive bounds exceeded")
        groups = defaultdict(list)
        entries, duplicate_groups, bad = [], [], []
        for m in members:
            d, _ = read_table(z, m)
            dates = pd.to_datetime(d["Date_Time"], errors="coerce")
            valid = dates.dropna()
            invalid = int(dates.isna().sum())
            reversals = int((valid.diff() < pd.Timedelta(0)).sum())
            if valid.empty:
                raise ValueError("workbook without valid timestamps")
            entry = dict(name=m.filename, start=valid.min().isoformat(),
                end=valid.max().isoformat(), rows=len(d), invalid_dates=invalid,
                backward_steps=reversals, table_digest=table_digest(d))
            entries.append(entry)
            groups[entry["table_digest"]].append(m)
            if invalid or reversals:
                bad.append(entry)
        redundant = set()
        for digest, group in groups.items():
            if len(group) < 2:
                continue
            a, _ = read_table(z, group[0])
            for m in group[1:]:
                b, _ = read_table(z, m)
                if not a.equals(b):
                    raise ValueError("table digest collision")
                redundant.add(m.filename)
            duplicate_groups.append([m.filename for m in group])
        retained = [e for e in entries if e["name"] not in redundant]
        original_overlap, original_touch = timeline(entries)
        overlap, touch = timeline(retained)
        return dict(cell=cell, archive_sha256=pin, original_workbooks=len(entries),
            retained_workbooks=len(retained), original_rows=sum(e["rows"] for e in entries),
            retained_rows=sum(e["rows"] for e in retained), duplicate_groups=duplicate_groups,
            original_overlaps=original_overlap, original_touches=original_touch,
            retained_overlaps=overlap, retained_touches=touch,
            timestamp_qc=bad, workbook_inventory=entries,
            retained_timestamp_order_pass=not bad and not overlap and not touch,
            physical_identity_adjudicated=False, historical_csv_modified=False,
            scientific_acceptance=False)

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path)
    p.add_argument("--cell",type=int,choices=PINS,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    result=audit(a.archive,a.cell)
    with a.output.open("x") as f:
        json.dump(result,f,indent=2,allow_nan=False)
    print(json.dumps({k:v for k,v in result.items() if k!="workbook_inventory"},indent=2),flush=True)
