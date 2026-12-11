import io
import json
import unittest
from urllib.error import HTTPError, URLError
from live_sender import SenderError, endpoint, read_samples, send, NoRedirect

BASE, SID, KEY = "https://example.com", "a"*32, "b"*43
ROWS = [{"t_s": 0, "values": {"battery_v": 370}}, {"t_s": 1, "values": {"battery_v": 371}}]


class Response(io.BytesIO):
    def __init__(self, data, status=201):
        super().__init__(json.dumps(data).encode())
        self.status = status


class Opener:
    def __init__(self, *answers):
        self.answers = iter(answers)
        self.calls = []
    def open(self, req, timeout):
        self.calls.append(req)
        answer = next(self.answers)
        if isinstance(answer, Exception):
            raise answer
        return answer


def ack(seq):
    return Response({"accepted": True, "sequence": seq})


def http_error(code, message):
    return HTTPError(BASE, code, "rejected", {}, io.BytesIO(json.dumps({"error": message}).encode()))


class LiveSenderTests(unittest.TestCase):
    def test_csv_validation(self):
        self.assertEqual(read_samples(io.StringIO("t_s,battery_v,coolant_temp_c\n0,370,\n"))[0]["values"], {"battery_v": 370, "coolant_temp_c": None})
        for value in ("t_s,vin\n0,x\n", "t_s,battery_v,battery_v\n0,1,2\n", "t_s,battery_v\n0,NaN\n", "t_s,battery_v\n0,1\n0,2\n", "t_s,battery_v\n0,1,2\n"):
            with self.subTest(value=value), self.assertRaises(SenderError):
                read_samples(io.StringIO(value))

    def test_origin_and_redirect(self):
        self.assertIn("/samples", endpoint("http://127.0.0.1:8000", SID))
        for base in ("http://example.com", "https://a:b@example.com", "https://example.com/path", "https://example.com?key=x"):
            with self.assertRaises(SenderError):
                endpoint(base, SID)
        self.assertIsNone(NoRedirect().redirect_request())

    def test_pacing_and_write_key(self):
        op, pauses = Opener(ack(5), ack(6)), []
        self.assertEqual(send(BASE, SID, KEY, ROWS, opener=op, sleep=pauses.append), 2)
        self.assertEqual(pauses, [0.25])
        self.assertEqual(op.calls[0].get_header("Authorization"), "Bearer " + KEY)
        self.assertNotIn(KEY, op.calls[0].full_url)

    def test_explicit_rate_rejection_retries_same_sample(self):
        op, pauses = Opener(http_error(429, "Maximum five samples per second"), ack(1), ack(2)), []
        self.assertEqual(send(BASE, SID, KEY, ROWS, opener=op, sleep=pauses.append), 2)
        self.assertEqual(op.calls[0].data, op.calls[1].data)
        self.assertEqual(pauses, [0.5, 0.25])

    def test_no_retry_on_uncertain_network_result(self):
        op = Opener(ack(1), URLError("secret details"), ack(2))
        with self.assertRaisesRegex(SenderError, "1 confirmed") as caught:
            send(BASE, SID, KEY, ROWS, opener=op, sleep=lambda _: None)
        self.assertNotIn("secret", str(caught.exception))
        self.assertEqual(len(op.calls), 2)

    def test_no_retry_on_capacity_or_revocation(self):
        for code, msg in ((429, "Session sample limit"), (403, "Invalid session or key"), (503, "Temporary session storage unavailable")):
            op = Opener(http_error(code, msg), ack(1))
            with self.assertRaises(SenderError):
                send(BASE, SID, KEY, ROWS, opener=op, sleep=lambda _: None)
            self.assertEqual(len(op.calls), 1)

    def test_ack_sequence_mismatch_stops(self):
        op = Opener(ack(1), ack(3))
        with self.assertRaisesRegex(SenderError, "unconfirmed"):
            send(BASE, SID, KEY, ROWS, opener=op, sleep=lambda _: None)

    def test_retries_bounded(self):
        op = Opener(*(http_error(429, "Maximum five samples per second") for _ in range(3)))
        with self.assertRaises(SenderError):
            send(BASE, SID, KEY, ROWS, opener=op, sleep=lambda _: None)
        self.assertEqual(len(op.calls), 3)
