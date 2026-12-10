from pathlib import Path
import sys
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from preflight_external_charging_network import evaluate, REQUIREMENTS, main


def claims(source="caltrans_30_30"):
    return {"source": source, "release_sha256": "a" * 64,
            "checks": dict.fromkeys(REQUIREMENTS, True)}


def test_complete_claim_never_accepts():
    r = evaluate(claims())
    assert r["status"] == "REQUIRES_INDEPENDENT_REVIEW"
    assert r["independent_network_acceptance"] is False
    assert r["holdout_scored"] is False


@pytest.mark.parametrize("source", ["jiaxing_figshare_28182251", "acn_data"])
def test_known_blocked(source):
    assert evaluate(claims(source))["status"] == "BLOCKED"


@pytest.mark.parametrize("key", REQUIREMENTS)
def test_every_requirement_is_mandatory(key):
    c = claims()
    c["checks"][key] = False
    r = evaluate(c)
    assert r["status"] == "BLOCKED" and key in r["blockers"]


def test_missing_digest():
    c = claims()
    c["release_sha256"] = None
    assert evaluate(c)["status"] == "BLOCKED"


@pytest.mark.parametrize("bad", [1, "true", None, []])
def test_nonboolean_rejected(bad):
    c = claims()
    c["checks"][REQUIREMENTS[0]] = bad
    with pytest.raises(ValueError):
        evaluate(c)


def test_extra_fields_rejected():
    c = claims()
    c["station_ids"] = ["private"]
    with pytest.raises(ValueError):
        evaluate(c)


@pytest.mark.parametrize("bad", ['{"source":"x","source":"y"}', '{"source":NaN}'])
def test_cli_invalid_json(tmp_path, bad):
    p = tmp_path / "claims.json"
    p.write_text(bad)
    assert main(["--claims", str(p)]) == 2
