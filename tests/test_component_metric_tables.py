"""Read-only retained metric consistency; no model acceptance."""
import importlib.util
from pathlib import Path
import shutil

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("component_metric_audit", ROOT / "scripts/audit_component_metric_tables.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def test_retained_tables_and_scientific_boundary():
    report = module.audit(ROOT)
    assert report["independent_ev_acceptance"] is False
    assert report["model_training_performed"] is False
    assert report["bmw"]["scored_windows"] == 547
    assert report["bmw"]["pooled_rmse_v"] == pytest.approx(1.8721695261571714)
    assert [r["horizon_cycles"] for r in report["nasa"]] == [1, 5, 10]
    assert report["nasa"][2]["pooled_coverage"] == pytest.approx(0.8020833333333334)
    assert report["motor_b"]["selected"]["test_mae_log"] > report["motor_b"]["best_tuning_baseline"]["test_mae_log"]
    assert report["motor_b"]["width_log"] == pytest.approx(0.16076073143585431)
    assert len(report["source_sha256"]) == 8


def test_changed_summary_is_rejected(tmp_path):
    report = module.audit(ROOT)
    for name in report["source_sha256"]:
        dst = tmp_path / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, dst)
    path = tmp_path / "components/battery/results/monitoring_summary.json"
    import json
    changed = json.loads(path.read_text())
    changed["mae_v"] = 0.01
    path.write_text(json.dumps(changed))
    with pytest.raises(ValueError, match="BMW MAE"):
        module.audit(tmp_path)
