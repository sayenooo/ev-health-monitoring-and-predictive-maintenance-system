"""Send an explicit, non-sensitive CSV to a temporary HealthCar session.
No physical vehicle authentication or fault diagnosis. Standard library only.
"""
import argparse
import csv
import json
import math
import os
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

CHANNELS = {"battery_v", "motor_vibration_rms", "inverter_temp_c",
            "coolant_temp_c", "charging_kw"}
MAX_ROWS = 600
MAX_REPLY = 4096


class SenderError(Exception):
    """Safe diagnostic without credentials or raw response contents."""


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def endpoint(base, session_id):
    try:
        u = urlsplit(base)
        safe = (u.scheme == "https" and u.hostname and u.port in (None, 443)
                or u.scheme == "http" and u.hostname in ("127.0.0.1", "localhost", "::1"))
        if not safe or u.username or u.password or u.path not in ("", "/") or u.query or u.fragment:
            raise ValueError
    except ValueError:
        raise SenderError("Use an HTTPS origin or HTTP loopback origin only.") from None
    if not re.fullmatch(r"[a-f0-9]{32}", session_id):
        raise SenderError("Invalid session identifier.")
    return base.rstrip("/") + "/api/live/sessions/" + session_id + "/samples"


def read_samples(stream):
    reader = csv.DictReader(stream)
    fields = reader.fieldnames or []
    if len(fields) != len(set(fields)) or "t_s" not in fields or not set(fields) - {"t_s"} or not set(fields) <= CHANNELS | {"t_s"}:
        raise SenderError("Invalid CSV channel headers.")
    rows, prev = [], -1
    for row in reader:
        if len(rows) >= MAX_ROWS or None in row or any(v is None for v in row.values()):
            raise SenderError("CSV row count or column mismatch.")
        try:
            t = float(row["t_s"])
            vals = {k: float(v) if v.strip() else None for k, v in row.items() if k != "t_s"}
        except (ValueError, TypeError, OverflowError):
            raise SenderError("Invalid numeric CSV measurement.") from None
        if not math.isfinite(t) or not prev < t <= 1e9 or t < 0 or any(v is not None and not math.isfinite(v) for v in vals.values()):
            raise SenderError("Invalid timestamp or nonfinite measurement.")
        rows.append({"t_s": t, "values": vals})
        prev = t
    if not rows:
        raise SenderError("CSV contains no samples.")
    return rows


def decode_response(resp):
    raw = resp.read(MAX_REPLY + 1)
    if len(raw) > MAX_REPLY:
        raise SenderError("Response too large; delivery unconfirmed.")
    try:
        result = json.loads(raw)
    except (ValueError, UnicodeError):
        raise SenderError("Invalid response; delivery unconfirmed.") from None
    if not isinstance(result, dict):
        raise SenderError("Invalid response; delivery unconfirmed.")
    return result


def send(base, session_id, key, rows, *, opener=None, sleep=time.sleep):
    url = endpoint(base, session_id)
    if not re.fullmatch(r"[A-Za-z0-9_-]{43}", key):
        raise SenderError("Invalid write key.")
    if not 0 < len(rows) <= MAX_ROWS:
        raise SenderError("Invalid sample count.")
    opener = opener or build_opener(NoRedirect())
    confirmed, previous = 0, None
    for sample in rows:
        raw = json.dumps(sample, allow_nan=False).encode("utf-8")
        req = Request(url, data=raw, method="POST",
                      headers={"Authorization": "Bearer " + key,
                               "Content-Type": "application/json", "Cache-Control": "no-store"})
        for attempt in range(3):
            try:
                with opener.open(req, timeout=8) as resp:
                    result = decode_response(resp)
                    seq = result.get("sequence")
                    if resp.status != 201 or result.get("accepted") is not True or type(seq) is not int or not 1 <= seq <= MAX_ROWS or (previous is not None and seq != previous + 1):
                        raise SenderError("Unexpected acknowledgment; delivery unconfirmed.")
                    previous = seq
                    confirmed += 1
                    break
            except HTTPError as exc:
                with exc:
                    if exc.code == 429 and attempt < 2 and decode_response(exc).get("error") == "Maximum five samples per second":
                        sleep(0.5 * (attempt + 1))
                        continue
                    raise SenderError("HTTP " + str(exc.code) + "; stopped after " + str(confirmed) + " confirmed samples.") from None
            except (URLError, TimeoutError, OSError):
                raise SenderError("Network error; delivery unconfirmed. Stopped after " + str(confirmed) + " confirmed samples; inspect the session before resuming.") from None
        if confirmed < len(rows):
            sleep(0.25)
    return confirmed


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base", required=True)
    p.add_argument("--session", required=True)
    p.add_argument("--csv", required=True)
    args = p.parse_args(argv)
    try:
        with open(args.csv, encoding="utf-8-sig", newline="") as stream:
            rows = read_samples(stream)
        count = send(args.base, args.session, os.environ.get("HEALTHCAR_WRITE_KEY", ""), rows)
    except (SenderError, OSError, csv.Error, UnicodeError) as exc:
        print(str(exc) if isinstance(exc, SenderError) else "Cannot read CSV or complete request.", file=sys.stderr)
        return 1
    print(json.dumps({"confirmed_samples": count, "physical_vehicle_verified": False}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
