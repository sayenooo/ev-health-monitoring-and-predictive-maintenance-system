"""Execute prospective fit receipts on the four previously selected NASA Ridge folds.
No candidate selection, no new scores, no changes to retained models or metrics.
"""
import argparse,json,tempfile
from pathlib import Path
from healthcar.forecasting import FEATURES,load_cells,make_samples,models
from healthcar.fit_receipts import fit_with_receipt,verify_artifact,digest

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"components/battery"

def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    source=BASE/"data/processed/nasa_capacity.csv"
    protocol=BASE/"results/nasa_unseen_cells/protocol.json"
    from pandas import read_csv
    metrics=BASE/"results/nasa_unseen_cells/heldout_cell_metrics.csv"
    selected=read_csv(metrics)
    cells=load_cells(source)
    if len(cells)!=636:raise ValueError("source row count")
    receipts=[]
    with tempfile.TemporaryDirectory(prefix="fit-receipt-pilot-") as tmp:
        for role in json.loads(protocol.read_text())["outer_roles"]:
            h=role["horizon"];test=role["heldout_cell"]
            row=selected[(selected.horizon==h)&(selected.heldout_cell==test)]
            if len(row)!=1:raise ValueError("historical selection not unique")
            if row.iloc[0].selected_model!="ridge":continue
            d=make_samples(cells,h)
            artifact=Path(tmp)/f"{test}-h{h}.joblib"
            r=fit_with_receipt(models()["ridge"],d[d.battery_id.isin(role["fit_ids"])],
                d[d.battery_id==role["calibration_cell"]],d[d.battery_id==test],
                features=FEATURES,target="future_soh",key_columns=["battery_id","discharge_index","target_cycle"],
                group_column="battery_id",artifact_path=artifact,source_path=source,run_id=f"NASA-{test}-h{h}")
            if not verify_artifact(r,artifact,source):raise ValueError("receipt verification")
            r["artifact_verified_in_execution"]=True
            receipts.append(r)
    if len(receipts)!=4:raise ValueError("historical ridge inventory")
    result=dict(scope="new isolated fit-receipt pilot on previously exposed laboratory data; no model promotion or new accuracy claims",
        receipts=receipts,protocol_sha256=digest(protocol),historical_selection_sha256=digest(metrics),
        historical_artifacts_replaced=False,artifacts_retained=False,scientific_acceptance=False)
    with a.output.open("x") as f:json.dump(result,f,indent=2,allow_nan=False)
    print(json.dumps(result,indent=2,allow_nan=False))
if __name__=="__main__":main()
