# Deployment guide

> Status: the **local** steps (§1) were run for the unit tests only (`pytest`). Running the function inside the Functions host (`func start`) and everything in §2–§3 is **not verified** by the repo author (no Azure subscription / Core Tools available). Commands follow Microsoft's documented CLI; flags change, so check `az functionapp create --help`.

## 1. Local development

### 1.1 Run the tests (no Azure needed) ✅
```bash
cd azure-function
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python -m pytest -v          # expect 45 passed
```

### 1.2 Run the function locally 🧪
Install [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local) and [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) (or set a real storage connection string).
```bash
cd azure-function
cp local.settings.json.example local.settings.json     # git-ignored, holds no secrets here
func start
```
Locally, function-level auth keys are not enforced, so the call needs no key:
```bash
curl -s -X POST http://localhost:7071/api/validate-equipment-request \
  -H "Content-Type: application/json" \
  -d '{"requesterName":"Sam Staff","department":"Outpatient","equipmentType":"Laptop","quantity":3,"justification":"Replacing three unsupported laptops."}'
```
Expected: HTTP 200 with `"status":"valid"`.
```bash
# invalid: expect HTTP 422 with an errors[] array
curl -i -X POST http://localhost:7071/api/validate-equipment-request \
  -H "Content-Type: application/json" -d '{"quantity":99}'
```

## 2. Azure deployment 🧪

### 2.0 Before you start
- Azure free account; **set a budget alert** (Cost Management → Budgets) first.
- Pick names (storage account names: lowercase letters/digits, globally unique).

### 2.1 Create resources
```bash
RG=rg-clinic-ai-demo; LOC=westeurope
STG=stclinicai$RANDOM; APP=func-clinic-eq-$RANDOM

az login
az group create -n $RG -l $LOC
az storage account create -n $STG -g $RG -l $LOC --sku Standard_LRS --min-tls-version TLS1_2 --allow-blob-public-access false
az functionapp create -g $RG -n $APP --storage-account $STG \
  --consumption-plan-location $LOC --os-type Linux \
  --runtime python --runtime-version 3.12 --functions-version 4
```
> Microsoft is steering new Linux apps toward the **Flex Consumption** plan; if `--consumption-plan-location` is rejected in your CLI/region, use `az functionapp create --flexconsumption-location ...` per current docs.

### 2.2 Harden
```bash
az functionapp update -g $RG -n $APP --set httpsOnly=true
az functionapp config set -g $RG -n $APP --min-tls-version 1.2 --ftps-state Disabled
```
Enable Application Insights (portal: Function App → Application Insights → Turn on) so logs reach it.

### 2.3 Publish
```bash
cd azure-function
func azure functionapp publish $APP
```
Check the portal → Functions: `validate_equipment_request_http` and `health`.

### 2.4 Get the key (do not commit it, do not paste it in chat or screenshots)
```bash
KEY=$(az functionapp function keys list -g $RG -n $APP \
      --function-name validate_equipment_request_http --query default -o tsv)
curl -i -X POST https://$APP.azurewebsites.net/api/validate-equipment-request \
  -H "x-functions-key: $KEY" -H "Content-Type: application/json" \
  -d '{"requesterName":"Sam Staff","department":"Outpatient","equipmentType":"Laptop","quantity":3,"justification":"Replacing three unsupported laptops."}'
# Without the key you should get 401:
curl -i -X POST https://$APP.azurewebsites.net/api/validate-equipment-request -d '{}'
```
Use the key only in the **custom connector connection**. Rotate it from the portal if exposed.

### 2.5 Secrets and configuration
The function currently needs **no secrets**. If you add any (e.g., a downstream API), store them in **Key Vault** and reference them from App Settings (`@Microsoft.KeyVault(...)`), with a managed identity. Never commit `local.settings.json`.

### 2.6 Production upgrade path
Entra ID auth on the Function App (App Service Authentication) + OAuth custom connector; private endpoints/IP restrictions; Bicep/azd; deployment slots; alerts on 5xx rate.

### 2.7 Clean up (avoid charges)
```bash
az group delete -n $RG --yes --no-wait
```

## 3. Microsoft platform deployment order 🧪
1. Tenant/trials and test users, Entra groups (`sharepoint/permissions-design.md`)
2. SharePoint site, libraries, list; upload docs (`python tools/md_to_docx.py`)
3. Deploy the function (§2); smoke test with curl
4. Create the custom connector (`custom-connector/connector-design.md`); test
5. Build the flow (`power-automate/equipment-request-flow.md`); test with sample inputs
6. Build the agent (`copilot-studio/setup-guide.md`); wire the flow into the topic
7. Publish to Teams / web channel; run `tests/test-cases.md`; fill in the report; add screenshots to the repo (`docs/evidence/`) with tenant identifiers blurred

## 4. Environments (recommended for realism)
Dev → Test → Prod Power Platform environments with **solutions** for the flow, connector, and agent; use environment variables for the function URL. Not required for the MVP.
