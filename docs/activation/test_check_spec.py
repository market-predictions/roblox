"""Offline regression fixture for the subset observed in Roblox OpenAPI."""
import unittest
from docs.activation.check_spec import check


def fixture():
    request = "CreateUniverseOperationRequest"
    response = "CreateUniverseOperationResponse"
    prefix = "#/components/schemas/"
    integer = {"type": "integer", "format": "int64"}
    body = {"allOf": [{"$ref": prefix + request}]}
    result = {"$ref": prefix + response}
    op = {
        "operationId": "Places_CreateUniverse",
        "security": [{"roblox-api-key": []}, {"roblox-oauth2": ["universe:write"]}],
        "x-roblox-scopes": [{"name": "universe:write", "targetResourceSpecifier": ""}],
        "requestBody": {"content": {"application/json": {"schema": body}}},
        "responses": {"200": {"content": {"application/json": {"schema": result}}}},
    }
    schemas = {
        request: {"properties": {"templatePlaceId": integer, "isPublish": {"type": "boolean"}}},
        response: {"properties": {"universeId": integer, "rootPlaceId": integer}},
    }
    return {"paths": {"/universes/v1/universes/create": {"post": op}},
            "components": {"schemas": schemas}}, op


class ContractTests(unittest.TestCase):
    def test_reviewed_subset(self):
        check(fixture()[0])

    def test_authorization_drift(self):
        for change in (
            {"security": [{"roblox-oauth2": ["universe:write"]}]},
            {"x-roblox-scopes": [{"name": "legacy-universe:manage", "targetResourceSpecifier": ""}]},
            {"x-roblox-scopes": [{"name": "universe:write", "targetResourceSpecifier": "universeId"}]},
            {"x-roblox-scopes": [{"name": "universe:write"}]},
            {"parameters": [{"name": "groupId", "required": True}]},
        ):
            spec, op = fixture()
            op.update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                check(spec)
