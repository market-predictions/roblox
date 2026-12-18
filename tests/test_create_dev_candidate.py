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
