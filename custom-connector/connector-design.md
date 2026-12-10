# Custom connector design

> Status: 📝 design + `validate-equipment-request.swagger.json` (valid JSON, OpenAPI 2.0) · 🧪 import/test in your tenant. Custom connectors are a **premium** capability.

## What a custom connector is (interview answer)
A custom connector is a wrapper around a REST API described by an OpenAPI (Swagger 2.0) definition plus an authentication scheme. Once created, the API appears in Power Automate and Copilot Studio as a named action with typed inputs/outputs, so makers do not hand-write HTTP calls, and admins can govern it with DLP policies.

## Connector vs. plain HTTP action
| | Custom connector | HTTP action |
|---|---|---|
| Reusability | High: named, typed action, shareable | Low: copy/paste per flow |
| Governance | DLP policy can allow/block this specific connector | Governed only as the generic HTTP connector |
| Secrets | Stored in the connection | Often end up in the flow (avoid) |
| Setup effort | Higher | Lowest |
| Licensing | Premium | Premium |
**Recommendation:** use the connector for the portfolio (shows more skill); the HTTP action is an acceptable fallback if connector import fails.

## Definition
- Host: `<your-function-app>.azurewebsites.net`, base path `/api`, HTTPS only
- Operation: `ValidateEquipmentRequest` → `POST /validate-equipment-request`
- Request/response schemas match `azure-function/function_app.py`
- Responses: `200` typed; `default` covers 400/413/422/500 error shapes
- Optional header `x-correlation-id`, set by the flow

## Authentication
| Option | Use | Notes |
|---|---|---|
| **API key** (`x-functions-key`) | MVP / demo | Function key is entered once in the connection; **never commit it**; rotate periodically |
| **OAuth 2.0 with Microsoft Entra ID** | Production | Protect the Function App with App Service Authentication; connector uses an app registration; no shared static secret |

## Create it (manual)
1. Deploy the function (`docs/deployment-guide.md`); note host name.
2. Power Automate → Data → **Custom connectors** → New → **Import an OpenAPI file** → select `validate-equipment-request.swagger.json`.
3. Replace the placeholder host. On the Security tab pick API Key: parameter label `API key`, name `x-functions-key`, location Header.
4. Definition tab: confirm action `ValidateEquipmentRequest`; verify body and response schemas.
5. Test tab: create a connection (paste the function key) and run the sample payload from `equipment-request-flow.md`.
6. Add the action in the flow.

## Behaviour to remember
- Non-2xx responses make the action **fail**, so the flow's Catch scope reads the 422 body (see flow design).
- The `default` response lets the designer show error fields, but still treats the run as failed.
- Changing the swagger after use creates a new version of the connector; update dependent flows.

## Security checklist
- [ ] HTTPS only; Function App `httpsOnly=true`, TLS 1.2+
- [ ] Function authentication level `FUNCTION` (code) or Entra auth on the app
- [ ] Key stored in connection / Key Vault, not in the repo or flow
- [ ] DLP policy: connector placed in the same group as SharePoint (Business) to avoid being blocked together with consumer connectors
- [ ] Optionally restrict the Function App by IP/service tag
