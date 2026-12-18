import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

from scripts import create_dev_candidate as v


class CreationTests(unittest.TestCase):
    def setUp(self):
        env = {"CONFIRM": "CREATE_ONE_EMPTY_BASEPLATE", "ROBLOX_PROVISIONING_API_KEY": "fake"}
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.marker = Path(directory.name) / "attempt"
        for context in (patch.dict(os.environ, env, clear=True), patch("urllib.request.build_opener")):
            self.opener = context.start()
            self.addCleanup(context.stop)
        self.send = self.opener.return_value.open
        self.send.return_value.__enter__.return_value.status = 200
        self.read = self.send.return_value.__enter__.return_value.read

    def reserve(self, ref):
        self.assertEqual(ref, "refs/tags/provision-dev-12222313988-attempted")
        self.marker.touch(exist_ok=False)
        return True

    def test_confirmation(self):
        del os.environ["CONFIRM"]
        with self.assertRaisesRegex(SystemExit, "not confirmed"):
            v.main(create_ref=self.reserve)
        self.assertFalse(self.marker.exists())
        self.opener.assert_not_called()

    def test_inactive_and_uncertain_reservation(self):
        for store in (None, lambda ref: False, lambda ref: 1):
            with self.assertRaisesRegex(SystemExit, "reservation"):
                v.main(create_ref=store)
        self.opener.assert_not_called()

    def assert_locked(self):
        with self.assertRaisesRegex(SystemExit, "reservation"):
            v.main(create_ref=self.reserve)
        self.send.assert_called_once()

    def test_single_request(self):
        self.read.return_value = b'{"universeId":123,"rootPlaceId":456}'
        with patch("builtins.print") as output:
            v.main(create_ref=self.reserve)
            output.assert_any_call('{"universeId": 123, "rootPlaceId": 456}')
        req = self.send.call_args.args[0]
        self.assertEqual(req.full_url, "https://apis.roblox.com/universes/v1/universes/create")
        self.assertEqual(json.loads(req.data), {"templatePlaceId": 95206881, "isPublish": False})
        self.assert_locked()

    def test_timeout(self):
        self.send.side_effect = TimeoutError("CANARY")
        with self.assertRaisesRegex(SystemExit, "outcome unknown") as err:
            v.main(create_ref=self.reserve)
        self.assertNotIn("CANARY", str(err.exception))
        self.assert_locked()

    def test_http_failure(self):
        self.send.side_effect = HTTPError(v.URL, 403, "CANARY", {}, None)
        with self.assertRaisesRegex(SystemExit, "HTTP 403") as err:
            v.main(create_ref=self.reserve)
        self.assertNotIn("CANARY", str(err.exception))
        self.assert_locked()

    def test_invalid_response(self):
        for body in (b"CANARY", b" " * 65537, b"{}", b'{"universeId":true,"rootPlaceId":1}',
                     b'{"universeId":1,"rootPlaceId":0}'):
            with self.subTest(size=len(body)):
                self.read.return_value = body
                with self.assertRaisesRegex(SystemExit, "outcome unknown") as err:
                    v.main(create_ref=self.reserve)
                self.assertNotIn("CANARY", str(err.exception))
                self.assert_locked()
                self.marker.unlink()
                self.send.reset_mock()

    def test_create_only_marker(self):
        sha = "a" * 40
        response = self.send.return_value.__enter__.return_value
        response.status = 201
        self.read.return_value = json.dumps({
            "ref": v.ATTEMPT_REF, "object": {"type": "commit", "sha": sha}
        }).encode()
        self.assertTrue(v.reserve_github(v.ATTEMPT_REF, token="stub", sha=sha))
        req = self.send.call_args.args[0]
        self.assertEqual(req.method, "POST")
        self.assertEqual(req.full_url, "https://api.github.com/repos/market-predictions/roblox/git/refs")
        self.assertEqual(json.loads(req.data), {"ref": v.ATTEMPT_REF, "sha": sha})
        self.assertFalse(v.reserve_github(v.ATTEMPT_REF, token="stub", sha="b" * 40))
        self.assertFalse(v.reserve_github("other", token="stub", sha=sha))
        self.assertEqual(self.send.call_count, 2)

    def test_github_errors_never_reach_roblox(self):
        def reserve(ref):
            return v.reserve_github(ref, token="stub", sha="a" * 40)

        for error in (TimeoutError(), HTTPError("mock", 409, "conflict", {}, None),
                      HTTPError("mock", 422, "exists", {}, None), None):
            self.send.reset_mock()
            self.send.side_effect = error
            with self.assertRaisesRegex(SystemExit, "reservation"):
                v.main(create_ref=reserve)
            self.send.assert_called_once()
            self.assertEqual(self.send.call_args.args[0].host, "api.github.com")

    def test_unexpected_status(self):
        self.send.return_value.__enter__.return_value.status = 202
        self.read.return_value = b'{"universeId":123,"rootPlaceId":456}'
        with self.assertRaisesRegex(SystemExit, "outcome unknown"):
            v.main(create_ref=self.reserve)
        self.assert_locked()
