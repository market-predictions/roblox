import io
import json
import os
import unittest
from unittest.mock import patch, MagicMock
from scripts import provision_dev

class ProvisionTests(unittest.TestCase):
    def setUp(self):
        self.env = {"CONFIRM": "CREATE_PRIVATE_DEV", "TEMPLATE_PLACE_ID": "123", "ROBLOX_PROVISIONING_API_KEY": "fake-test-key"}

    def test_confirmation(self):
        with patch.dict(os.environ, {**self.env, "CONFIRM": "no"}, clear=True), patch("urllib.request.build_opener") as network:
            with self.assertRaises(SystemExit):
                provision_dev.main()
            network.assert_not_called()

    def test_missing_secret(self):
        with patch.dict(os.environ, {**self.env, "ROBLOX_PROVISIONING_API_KEY": ""}, clear=True), patch("urllib.request.build_opener") as network:
            with self.assertRaises(SystemExit):
                provision_dev.main()
            network.assert_not_called()

    def test_single_request(self):
        with patch.dict(os.environ, self.env, clear=True), patch("urllib.request.build_opener") as network:
            response = network.return_value.open.return_value.__enter__.return_value
            response.read.return_value = json.dumps({"universeId": 456, "rootPlaceId": 789})
            provision_dev.main()
            network.return_value.open.assert_called_once()
            req = network.return_value.open.call_args.args[0]
            self.assertEqual(req.get_method(), "POST")
            self.assertEqual(json.loads(req.data), {"templatePlaceIdToUse": 123})

    def test_uncertain_failure_no_retry(self):
        with patch.dict(os.environ, self.env, clear=True), patch("urllib.request.build_opener") as network:
            network.return_value.open.side_effect = TimeoutError()
            with self.assertRaises(SystemExit):
                provision_dev.main()
            network.return_value.open.assert_called_once()

if __name__ == "__main__":
    unittest.main()
