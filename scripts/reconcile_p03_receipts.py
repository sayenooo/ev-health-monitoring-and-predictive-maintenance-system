"""Reconcile retained P0.3 aggregate receipts, not primary data or physical identity."""
import hashlib
import json
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
A="reports/battery_primary_capacity_audit_20261211/"
B="reports/calce_cross_cell_lineage_20261211/"
PINS={
    B+"discharge_counter_receipt.json":"ab7d027220baef28f50699720ec3fb609fdbc714",
    B+"trace_reuse_receipt.json":"1fd65a53829da222ece7aa409a5edb4e4b282e04",
    A+"nasa_final_artifact_byte_verification.json":"ac9e321d548d43046cf8c7dec8869ceba83eab0b",
    A+"calce_primary_reconstruction_summary.json":"0ce504e9371a44ba09559de045ab30d4d877f7b4",
    A+"calce_full_chronology_followup_20261211.json":"ebc4cc52a9faa348c75786e6fc416cb8a1361d02",
}

def require(ok,message):
    if not ok: raise ValueError(message)

def load(root,path,pin):
    raw=(root/path).read_bytes()
    # Git blob identity is independent of checkout newline conversion.
    normalized=raw.replace(b"\r\n",b"\n")
    require(any(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==pin for b in (raw,normalized)), "receipt pin mismatch: "+path)
    return json.loads(raw)

def reconcile(counter,trace,nasa,rec,chrono):
    cells=set(range(33,39))
    d={x["cell"]:x for x in counter["cells"]}
    t={x["receipt"]["cell"]:x["receipt"] for x in chrono["results"]}
    c={int(x["cell"].split("-")[1]):x for x in rec["cells"]}
    l={int(k):v for k,v in trace["cell_counts"].items()}
    require(len(counter["cells"])==len(chrono["results"])==len(rec["cells"])==6 and set(d)==set(t)==set(c)==set(l)==cells,"cell inventory")
    rows=[]
    for k in sorted(cells):
        x,y,z,w=c[k],d[k],t[k],l[k]
        q=y["counts"]
        require(x["archive_sha256"]==y["archive_sha256"]==z["archive_sha256"],"archive mismatch")
        require(x["workbooks"]==q["workbooks"]==z["original_workbooks"]==w["workbooks"],"workbooks mismatch")
        require(x["input_rows"]==q["rows"]==z["original_rows"]==w["rows"],"row mismatch")
        n=q["compared_cycles"]
        require(x["historical_rows"]==x["matched_rows"]==n==w["supported_curves"]==y["absolute_difference_ah"]["n"],"cycle mismatch")
        require(q["too_short_step7"]==w["unsupported_curves"] and q["local_cycles"]==w["local_cycles"]==n+q["too_short_step7"],"unsupported cycle mismatch")
        require(0<=q["within_1mAh"]<=q["within_10mAh"]<=n,"counter counts")
        require(z["retained_timestamp_order_pass"] is True and not any(z[f] for f in ("retained_overlaps","retained_touches","timestamp_qc")),"retained timeline")
        require(z["physical_identity_adjudicated"] is False and y["counter_independent_instrument_not_established"] is True,"scope drift")
        require(0<z["retained_rows"]<=z["original_rows"] and 0<z["retained_workbooks"]<=z["original_workbooks"],"retained counts")
        mae=y["absolute_difference_ah"]["mean"]
        require(math.isfinite(mae) and mae>=0,"invalid error")
        rows.append(dict(cell=k,cycles=n,within_1mAh=q["within_1mAh"],within_10mAh=q["within_10mAh"],retained_rows=z["retained_rows"],retained_workbooks=z["retained_workbooks"],counter_mae_ah=mae))
    total=lambda k:sum(x[k] for x in rows)
    require(total("cycles")==rec["matched_rows"]==trace["totals"]["supported_curves"]==5662,"total cycles")
    require(sum(x["input_rows"] for x in c.values())==rec["input_rows"]==trace["totals"]["rows"]==1767528,"total original rows")
    require(sum(x["workbooks"] for x in c.values())==rec["workbooks"]==trace["totals"]["workbooks"]==152,"total original workbooks")
    require(rec["input_rows"]-total("retained_rows")==rec["excess_parsed_rows"]==11535 and total("retained_workbooks")==150,"duplicate difference")
    require(total("within_1mAh")==5661 and total("within_10mAh")==5662,"total counter counts")
    require(trace["physical_identity_adjudicated"] is False and trace["all_offset_partial_search"] is False,"trace scope drift")
    require(nasa["expected_sha256"]==nasa["observed_sha256"] and nasa["zip_crc_pass"] is True,"NASA artifact integrity")
    require(sum(nasa["counts"].values())==nasa["row_count"]==nasa["unique_cell_discharge_keys"]==nasa["valid_count"]==nasa["recomputed_within_20ppm"]==636,"NASA count mismatch")
    require(nasa["source_publisher_zip_verified"] is False and nasa["official_algorithm_attested"] is False,"NASA scope drift")
    return dict(status="PASS_SCOPED_RECEIPT_RECONCILIATION",cells=rows,calce_cycles=total("cycles"),calce_counter_within_1mAh=total("within_1mAh"),calce_counter_within_10mAh=total("within_10mAh"),calce_pooled_counter_mae_ah=math.fsum(x["cycles"]*x["counter_mae_ah"] for x in rows)/total("cycles"),calce_retained_rows=total("retained_rows"),calce_retained_workbooks=total("retained_workbooks"),nasa_cycles=nasa["valid_count"],nasa_recomputed_mae_ah=nasa["recomputed_mae_ah"],nasa_publisher_zip_verified=False,official_algorithm_attested=False,physical_identity_adjudicated=False,raw_data_replayed=False,scientific_acceptance=False)

def run(root=ROOT):
    return reconcile(*(load(root,p,h) for p,h in PINS.items()))

if __name__=="__main__":
    print(json.dumps(run(),indent=2,allow_nan=False))
