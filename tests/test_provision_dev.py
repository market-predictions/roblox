import os
import unittest
from unittest.mock import patch
from scripts import provision_dev

class ProvisionTests(unittest.TestCase):
    def test_disabled_even_with_credentials_and_confirmation(self):
        with patch.dict(os.environ, {"CONFIRM":"CREATE_PRIVATE_DEV","TEMPLATE_PLACE_ID":"95206881","ROBLOX_PROVISIONING_API_KEY":"fake"}, clear=True), patch("urllib.request.urlopen") as network, patch("urllib.request.build_opener") as opener:
            with self.assertRaisesRegex(SystemExit, "Provisioning disabled"):
                provision_dev.main()
            network.assert_not_called()
            opener.assert_not_called()

    def test_workflow_has_no_credentials_or_checkout(self):
        from pathlib import Path
        workflow = Path(".github/workflows/provision-dev.yml").read_text()
        for forbidden in ("secrets.", "uses:", "provision_dev.py", "curl", "inputs."):
            self.assertNotIn(forbidden, workflow)
        self.assertIn("exit 1", workflow)

if __name__ == "__main__":
    unittest.main()
