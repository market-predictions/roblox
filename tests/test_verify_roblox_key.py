import unittest
import io
import contextlib
import urllib.error
from unittest.mock import patch
from scripts import verify_roblox_key as v

class VerifyTests(unittest.TestCase):
    def test_identity(self):
        good = dict(authorizedUserId=12222313988, enabled=True, expired=False, expirationTimeUtc='2099-01-01T00:00:00Z')
        self.assertTrue(v.assess(good))
        for change in (dict(authorizedUserId=1), dict(enabled=False), dict(expired=True), dict(expired=None)):
            self.assertFalse(v.assess(good | change))
        self.assertFalse(v.assess([]))

    def test_scope(self):
        scope = {"name":"universe","operations":["write"]}
        self.assertTrue(v.assess_scope({"scopes":[scope]}))
        legacy = {"name": "legacy-universe", "operations": ["manage"]}
        for scopes in (
            None, [], [scope, scope], [legacy], [scope, legacy],
            [scope | {"operations": ["read"]}],
            [scope | {"operations": ["publish"]}],
            [scope | {"operations": ["write", "read"]}],
            [scope | {"universeIds": ["*"]}],
            [scope | {"universeIds": ["123"]}],
            [scope | {"name": "universe.place"}],
        ):
            self.assertFalse(v.assess_scope({"scopes":scopes}))

    def test_missing_key(self):
        with patch.dict("os.environ", {}, clear=True), patch("urllib.request.build_opener") as opener:
            with self.assertRaises(SystemExit):
                v.main()
            opener.assert_not_called()

    def test_request(self):
        with patch.dict("os.environ", {"ROBLOX_PROVISIONING_API_KEY":"fake"}, clear=True), patch("urllib.request.build_opener") as opener:
            response = opener.return_value.open.return_value.__enter__.return_value
            response.read.return_value = b'{"authorizedUserId":12222313988,"enabled":true,"expired":false,"expirationTimeUtc":"2099-01-01T00:00:00Z","scopes":[{"name":"universe","operations":["write"]}]}'
            v.main()
            request = opener.return_value.open.call_args.args[0]
            self.assertEqual(request.full_url, v.URL)
            self.assertEqual(request.get_method(), "POST")
            opener.return_value.open.assert_called_once()

    def test_failure_no_retry(self):
        with patch.dict("os.environ", {"ROBLOX_PROVISIONING_API_KEY":"fake"}, clear=True), patch("urllib.request.build_opener") as opener:
            opener.return_value.open.side_effect = TimeoutError("sensitive")
            with self.assertRaisesRegex(SystemExit, "transport; no response details logged"):
                v.main()
            opener.return_value.open.assert_called_once()

    def test_expiration(self):
        for value in (None, '', 'bad', '2000-01-01T00:00:00Z', '2099-01-01T00:00:00', '2099-01-01T00:00:00+01:00'):
            self.assertFalse(v.assess_expiration({'expirationTimeUtc': value}))
        self.assertTrue(v.assess_expiration({'expirationTimeUtc': '2099-01-01T00:00:00Z'}))

    def test_redirect_handler(self):
        self.assertIsNone(v.NoRedirect().redirect_request(None, None, 302, '', {}, 'https://example.com'))

    def test_negative_network_cases(self):
        for failure in [urllib.error.HTTPError(v.URL, code, 'CANARY', {}, None) for code in (302, 401, 403, 429, 500)]:
            with self.subTest(code=failure.code), patch.dict('os.environ', {'ROBLOX_PROVISIONING_API_KEY':'CANARY'}, clear=True), patch('urllib.request.build_opener') as opener, contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()) as err:
                opener.return_value.open.side_effect = failure
                with self.assertRaises(SystemExit) as exc:
                    v.main()
                self.assertIn(f"HTTP {failure.code}", str(exc.exception))
                self.assertNotIn('CANARY', str(exc.exception) + out.getvalue() + err.getvalue())
                opener.return_value.open.assert_called_once()

    def test_invalid_and_oversized_response(self):
        for raw, category in ((b'CANARY', "invalid JSON"), (b'{}' + b' ' * 65535, "response too large")):
            with patch.dict('os.environ', {'ROBLOX_PROVISIONING_API_KEY':'CANARY'}, clear=True), patch('urllib.request.build_opener') as opener:
                opener.return_value.open.return_value.__enter__.return_value.read.return_value = raw
                with self.assertRaisesRegex(SystemExit, category + '; no response details logged'):
                    v.main()
                opener.return_value.open.assert_called_once()

    def test_schema_variants(self):
        good = dict(authorizedUserId=12222313988, enabled=True, expired=False,
                    expirationUtcTime='2099-01-01T00:00:00.1270000Z')
        self.assertTrue(v.assess(good))
        self.assertTrue(v.assess(good | {"authorizedUserId": "12222313988"}))
        for user in (True, 12222313988.0, "012222313988", "CANARY"):
            self.assertFalse(v.assess(good | {"authorizedUserId": user}))
        self.assertFalse(v.assess(good | {"expirationTimeUtc": "2000-01-01T00:00:00Z"}))
        self.assertTrue(v.assess(good | {"expirationTimeUtc": good["expirationUtcTime"]}))

    def test_safe_predicate_diagnostics(self):
        import json
        with patch.dict("os.environ", {"ROBLOX_PROVISIONING_API_KEY":"CANARY"}, clear=True), patch("urllib.request.build_opener") as opener:
            opener.return_value.open.return_value.__enter__.return_value.read.return_value = json.dumps({"authorizedUserId":"CANARY","enabled":True,"expired":False}).encode()
            with self.assertRaises(SystemExit) as exc:
                v.main()
            self.assertEqual(str(exc.exception), "Identity or validity not verified: authorized_user, future_expiration")
            opener.return_value.open.assert_called_once()

    def test_scope_diagnostics_redacted(self):
        scope = {"name": "universe", "operations": ["universe:write"], "universeIds": [], "CANARY": "CANARY"}
        data = {"scopes": [scope, {"name": "CANARY", "operations": ["CANARY"]}]}
        result = v.scope_diagnostics(data)
        self.assertIn("count_multiple", result)
        self.assertIn("ops_qualified_write", result)
        self.assertIn("universeIds_empty", result)
        self.assertNotIn("CANARY", result)
        self.assertFalse(v.assess_scope(data))
        self.assertEqual(v.scope_diagnostics({"scopes": "CANARY"}), "scopes_not_list")
        self.assertIn("entry_not_object", v.scope_diagnostics({"scopes": ["CANARY"]}))
