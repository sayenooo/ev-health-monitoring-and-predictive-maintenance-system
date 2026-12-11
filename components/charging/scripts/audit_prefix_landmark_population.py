"""Aggregate retrospective landmark feasibility on the pinned Jiaxing source.

Duration is used only to reconstruct retrospective eligibility and outcome.
It is never a predictor, real-time active-state assertion or substitute for
the missing measurement/receipt clocks. No model fit or individual output.
"""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile
import pandas as pd

SHA = "a97a1e13c0ab0b1dc5533266290b7fe557a563c28db3b53afc9f240f4d369181"
FLAGS = ["is_full_charge","is_user_stop","is_nonsystem_fault","is_system_issue","is_EV_fault","is_other_fault"]
TECH = FLAGS[2:5]

def main():
    p=argparse.ArgumentParser()
    p.add_argument("archive",type=Path)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    assert a.archive.stat().st_size==14901412
    assert hashlib.sha256(a.archive.read_bytes()).hexdigest()==SHA
    with ZipFile(a.archive) as z:
        assert z.testzip() is None
        with z.open("Dataset/Charging_Data.csv") as f:
            d=pd.read_csv(f,encoding="gb18030")
    assert len(d)==441077
    assert d[FLAGS].isin([0,1]).all().all() and d[FLAGS].sum(axis=1).eq(1).all()
    for c in ("Start Time","End Time"):
        d[c]=pd.to_datetime(d[c].str.replace("\t","",regex=False).str.strip(),errors="coerce")
    dur=(d["End Time"]-d["Start Time"]).dt.total_seconds()
    d=d.loc[dur.gt(0)].copy()
    d["duration_s"]=dur.loc[d.index]
    assert len(d)==441072
    tech=d[TECH].max(axis=1).eq(1)
    assert int(tech.sum())==61815
    assert int((tech&d.duration_s.le(1800)).sum())==49227
    # Reuse the historical source calendar; no invented timezone or report clock.
    test_start=pd.Timestamp("2021-07-01")
    test_end=pd.Timestamp("2022-01-01")
    max_end=d["End Time"].max()
    test=d["Start Time"].ge(test_start)&d["Start Time"].lt(test_end)&((d["Start Time"]+pd.Timedelta(minutes=30))<=max_end)
    post=d["Charging Post ID"].astype(str).str.replace("\t","",regex=False).str.strip()
    results={}
    for scope,mask in (("all_valid",pd.Series(True,index=d.index)),("historical_test_calendar",test)):
        rows=[]
        for minute in (5,10,15):
            eligible=mask&d.duration_s.gt(minute*60)
            positive=eligible&tech&d.duration_s.le(1800)
            competing=eligible&~tech&d.duration_s.le(1800)
            survive=eligible&d.duration_s.gt(1800)
            n=int(eligible.sum());pos=int(positive.sum())
            assert n==pos+int(competing.sum())+int(survive.sum())
            rows.append(dict(landmark_min=minute,source_sessions=int(mask.sum()),retrospective_eligible=n,
                ended_at_or_before_landmark=int((mask&~eligible).sum()),positive_technical=pos,
                competing_end_by_30=int(competing.sum()),end_after_30=int(survive.sum()),
                retrospective_prevalence=pos/n if n else None,
                eligible_post_ids=int(post[eligible].nunique()),positive_post_ids=int(post[positive].nunique()),
                actual_prefix_coverage_verified=False))
        results[scope]=rows
    dct=dict(source_sha256=SHA,raw_rows=441077,valid_rows=len(d),source_columns=list(d.columns),
             archive_crc_pass=True,landmarks=results,
             scope="retrospective duration-conditioned source feasibility; not actual known-at-issue activity or outcome-report ascertainment",
             source_local_clock=True,report_clocks_verified=False,
             measurement_prefix_available=False,independent_network=False,
             model_trained=False,scientific_acceptance=False,individual_rows_published=False)
    a.output.write_text(json.dumps(dct,indent=2)+"\n")
    print(json.dumps(dct,indent=2))
if __name__=="__main__": main()
