# Flow: Submit Equipment Request

> Status: 📝 design with exact expressions · 🧪 build and run it in your tenant.
> Action names below match the Power Automate designer at the time of writing; labels change. Cross-check with current docs.

## Purpose
Called by the Copilot Studio agent after the user confirms. Validates via the Azure Function, stores the request in SharePoint, returns a structured result. **It never throws an unhandled error back to the agent**; it always returns `outcome = created | invalid | error`.

## Trigger
**When an agent calls the flow** (Copilot Studio trigger). Inputs (all Text unless noted):

| Input | Source in topic |
|---|---|
| requesterName | Var.RequesterName |
| department | Var.Department |
| equipmentType | Var.EquipmentType |
| quantity (Text) | Var.Quantity |
| justification | Var.Justification |
| submittedByUPN | the signed-in user's email/UPN |

Quantity is passed as text deliberately; the function accepts integer-like strings and rejects the rest.

## Outputs (Respond to the agent)
`outcome`, `requestId`, `status`, `approvalRequired` (Text "true"/"false"), `errorMessage`, `correlationId`

## Variables (initialise at top)
| Variable | Type | Initial |
|---|---|---|
| correlationId | String | `guid()` |
| outcome | String | `error` (pessimistic default) |
| requestId | String | empty |
| status | String | empty |
| approvalRequired | String | `false` |
| errorMessage | String | `The request could not be processed.` |

## Structure (Try / Catch / Respond)

```
Initialize variables
Scope: TRY
  1. Validate Equipment Request          (custom connector action or HTTP POST to the function)
  2. Parse JSON (body)                   (schema = response schema in connector-design.md)
  3. Condition: Parse body.status == "valid"
       (Because HTTP 4xx fails the action, 422 is handled in CATCH. See below.)
  4. Get items (SharePoint) filter: CorrelationId eq '<correlationId>'     ← idempotency check
  5. Condition: length(body/value) == 0
       yes → 5a. Create item (SharePoint)  Status = if(approvalRequired,'Pending Approval','Submitted')
             5b. Compose requestId = concat('EQ-', formatDateTime(utcNow(),'yyyyMMdd'), '-', padLeft(string(outputs('Create_item')?['body/ID']),4,'0'))
             5c. Update item  Title = requestId
       no  → reuse existing item's Title/Status (retry-safe)
  6. Set variables: outcome=created, requestId, status, approvalRequired
Scope: CATCH      (Configure run after: has failed, is skipped, has timed out — on TRY)
  7. Compose statusCode = actions('Validate_Equipment_Request')?['outputs']?['statusCode']
  8. Condition: statusCode == 422
       yes → outcome = invalid
             errorMessage = join(body('Select_Errors'), '; ')   // 'Select' maps errors[] → "field: message"
       no  → outcome = error; errorMessage stays generic
             (log details: flow run URL via workflow()?['run']?['name'])
Respond to the agent       (Configure run after: is successful, has failed, is skipped, has timed out on BOTH scopes)
```

### Why this shape
- **One response action at the end** means exactly one reply path and no "flow finished but agent got nothing".
- **Pessimistic default `outcome=error`** means any path that forgets to set it fails safe.
- **Catch inspects the status code** because Power Automate treats non-2xx as failure; the function's 422 carries useful field errors that we want to relay to the user.
- **Idempotency check** (step 4) prevents duplicate rows if the agent retries or the flow is re-run with the same `correlationId`.
- **Request ID derived from the SharePoint item ID** is concurrency-safe (see architecture doc).

## Retry policy
| Action | Policy | Reason |
|---|---|---|
| Validate (HTTP/connector) | Fixed interval, 2 retries, 5 s (default is exponential on 408/429/5xx) | Safe: validation has no side effects |
| Create item / Update item | **None** | Duplicates; rely on idempotency + Catch instead |

## Security settings for the flow
- Turn on **Secure inputs** and **Secure outputs** for the Validate action (hides content from run history) and for Create item if justifications could be sensitive.
- Run the flow with a **service account** connection with Contribute on the Equipment Requests list only.
- Restrict who can edit the flow (co-owners) and who can run it (the agent).
- Do not place keys in expressions or in action URLs; use the connector connection.

## Manual test inputs (use in the flow's test pane)
```json
{ "requesterName":"Sam Staff","department":"Outpatient","equipmentType":"Laptop","quantity":"3","justification":"Replacing three unsupported laptops." }
```
Expected: outcome `created`, `requestId` like `EQ-YYYYMMDD-0001`, status `Submitted`, approvalRequired `false`.
Change `quantity` to `4` → `Pending Approval`, approvalRequired `true`. Change to `99` → `invalid`.
