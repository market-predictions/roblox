import unittest
from unittest.mock import patch
from scripts import create_dev_candidate as v

class CreationTests(unittest.TestCase):
    def test_confirmation(self):
        with patch.dict("os.environ", {}, clear=True), patch("urllib.request.build_opener") as opener:
            with self.assertRaises(SystemExit):
                v.main()
            opener.assert_not_called()

    def test_single_request(self):
        with patch.dict("os.environ", {"CONFIRM":"CREATE_ONE_EMPTY_BASEPLATE","ROBLOX_PROVISIONING_API_KEY":"fake"}, clear=True), patch("urllib.request.build_opener") as opener:
            opener.return_value.open.return_value.__enter__.return_value.read.return_value = b'{"universeId":123,"rootPlaceId":456}'
            v.main()
            opener.return_value.open.assert_called_once()

    def test_unknown_outcome(self):
        with patch.dict("os.environ", {"CONFIRM":"CREATE_ONE_EMPTY_BASEPLATE","ROBLOX_PROVISIONING_API_KEY":"fake"}, clear=True), patch("urllib.request.build_opener") as opener:
            opener.return_value.open.side_effect = TimeoutError("CANARY")
            with self.assertRaisesRegex(SystemExit, "outcome unknown"):
                v.main()
            opener.return_value.open.assert_called_once()
