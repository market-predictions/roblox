# P2 provisioning runbook

Selected template: Baseplate, rootPlaceId 95206881, creator Templates. Observed in discovery run https://github.com/market-predictions/roblox/actions/runs/50367362700, job 155384908047. Public visibility of the template does not establish visibility of a newly created universe.

## Activation gate
Do not dispatch until independent review, owner merge approval, green post-merge CI, and documented confirmation of private-by-default behavior for the creation endpoint. If that behavior cannot be established, stop and obtain a safe alternative. The current script does not enforce privacy.

After approval, inspect Creator Hub for existing DEV experiences, dispatch Provision DEV on main with template_place_id 95206881 and confirmation CREATE_PRIVATE_DEV. Never retry an ambiguous result before inspecting Creator Hub. Verify the resulting universe and root place IDs, expected account ownership and private visibility in Creator Hub. Do not deploy or publish. Revoke the temporary provisioning key after acceptance. Record evidence without credentials. Authentication and actual API response remain untested. Backlog #4 remains open; its P2 findings require disposition before P2 acceptance.

## API contract evidence
Official reference: https://create.roblox.com/docs/cloud/reference/features/universes (experimental creation endpoint, API key supported).
Official migration announcement: https://devforum.roblox.com/t/action-needed-sunsetting-apirobloxcom/1796897/1 (POST endpoint and required JSON field templatePlaceIdToUse; optional groupId omitted for caller ownership).
These sources support the implemented request but do not establish the current response schema or endpoint-specific default privacy. No live creation test has been performed. Activation remains blocked pending privacy evidence or a safe alternative.
