import unittest
from unittest.mock import patch
from scripts import verify_roblox_key as v

class VerifyTests(unittest.TestCase):
    def test_identity(self):
        good = dict(authorizedUserId=12222313988, enabled=True, expired=False)
        self.assertTrue(v.assess(good))
        for change in (dict(authorizedUserId=1), dict(enabled=False), dict(expired=True), dict(expired=None)):
            self.assertFalse(v.assess(good | change))
        self.assertFalse(v.assess([]))

    def test_scope(self):
        scope = {"name":"legacy-universe","operations":["manage"]}
        self.assertTrue(v.assess_scope({"scopes":[scope]}))
        for scopes in (None, [], [scope, scope], [{"name":"legacy-universe","operations":["read"]}], [{"name":"legacy-universe","operations":["manage","write"]}], [{"name":"legacy-universe","operations":["manage"],"universeIds":["*"]}]):
            self.assertFalse(v.assess_scope({"scopes":scopes}))

    def test_missing_key(self):
        with patch.dict("os.environ", {}, clear=True), patch("urllib.request.build_opener") as opener:
            with self.assertRaises(SystemExit):
                v.main()
            opener.assert_not_called()

    def test_request(self):
        with patch.dict("os.environ", {"ROBLOX_PROVISIONING_API_KEY":"fake"}, clear=True), patch("urllib.request.build_opener") as opener:
            response = opener.return_value.open.return_value.__enter__.return_value
            response.read.return_value = b'{"authorizedUserId":12222313988,"enabled":true,"expired":false,"scopes":[{"name":"legacy-universe","operations":["manage"]}]}'
            v.main()
            request = opener.return_value.open.call_args.args[0]
            self.assertEqual(request.full_url, v.URL)
            self.assertEqual(request.get_method(), "POST")
            opener.return_value.open.assert_called_once()

    def test_failure_no_retry(self):
        with patch.dict("os.environ", {"ROBLOX_PROVISIONING_API_KEY":"fake"}, clear=True), patch("urllib.request.build_opener") as opener:
            opener.return_value.open.side_effect = TimeoutError("sensitive")
            with self.assertRaisesRegex(SystemExit, "no response details logged"):
                v.main()
            opener.return_value.open.assert_called_once()
