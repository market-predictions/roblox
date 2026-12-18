"""Offline check of the reviewed subset of the Roblox OpenAPI document."""
import json
import sys


def check(spec):
    op = spec["paths"]["/universes/v1/universes/create"]["post"]
    schemas = spec["components"]["schemas"]
    request = "CreateUniverseOperationRequest"
    response = "CreateUniverseOperationResponse"
    body = op["requestBody"]["content"]["application/json"]["schema"]
    result = op["responses"]["200"]["content"]["application/json"]["schema"]
    prefix = "#/components/schemas/"
    if not (
        op["operationId"] == "Places_CreateUniverse"
        and {"roblox-api-key": []} in op["security"]
        and op["x-roblox-scopes"] == [{"name": "universe:write", "targetResourceSpecifier": ""}]
        and not any(p.get("required") for p in op.get("parameters", []))
        and {"$ref": prefix + request} in body.get("allOf", [body])
        and result["$ref"] == prefix + response
        and set(schemas[request].get("required", [])) <= {"templatePlaceId", "isPublish"}
        and schemas[request]["properties"]["isPublish"]["type"] == "boolean"
    ):
        raise ValueError("Review operation, authorization and request schema")
    for model, field in ((request, "templatePlaceId"), (response, "universeId"),
                         (response, "rootPlaceId")):
        prop = schemas[model]["properties"][field]
        if (prop["type"], prop["format"]) != ("integer", "int64"):
            raise ValueError(field)


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as source:
        check(json.load(source))
    print("Schema subset matches. Key authorization remains unverified.")
