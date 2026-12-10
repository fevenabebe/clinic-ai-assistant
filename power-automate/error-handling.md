# Error handling

> Status: 📝 design · 🧪 verify each row in your tenant

| # | Failure | Where detected | Behaviour | User sees |
|---|---|---|---|---|
| E1 | Missing/invalid field | Function → 422 | Catch maps errors to a message; `outcome=invalid` | Specific correction request, agent re-asks |
| E2 | Malformed JSON / bad body | Function → 400 | `outcome=error` | Generic failure + reference |
| E3 | Function unreachable / timeout / 5xx | HTTP action fails after retries | `outcome=error` | "Couldn't submit. Reference ABC" |
| E4 | Function key/auth rejected (401/403) | HTTP action | `outcome=error`; alert owner | Generic failure (never mention keys) |
| E5 | SharePoint create fails (throttling, permission) | Create item fails | Catch; no duplicate on retry because of idempotency check | Generic failure + reference |
| E6 | Update item (ID write-back) fails after create | Update item | Item exists with blank Title; Catch sets `outcome=error`. Recovery: a scheduled admin flow fills missing titles | Reference code; admin can find item by CorrelationId |
| E7 | Duplicate invocation | Step 4 | Returns existing request | Same request ID, no duplicate |
| E8 | Flow turned off / connection expired | Agent action fails | Agent **On Error** topic | "I'm having trouble submitting requests right now" |
| E9 | Quantity as text e.g. "three" | Function 422 | `quantity: must be a whole number` | Agent asks for a number |
| E10 | Patient identifier typed in justification | Function 422 `sensitive_data` | Rejected, not stored, not logged | Asked to remove identifiers |

## Principles
1. **Fail closed** and tell the truth: never claim "submitted" unless the item was created.
2. **No sensitive details in user-visible errors** (no stack traces, URLs, keys).
3. **One correlation ID** appears in: agent message, flow run, function logs (`x-correlation-id`), SharePoint item.
4. **Alerting:** on Catch for E3–E6, send a notification to an admin mailbox/Teams channel with the flow run link and correlation ID (not the payload).
5. **Run history is a data store.** Secure inputs/outputs where payloads may be sensitive, and limit who can see runs.

## Troubleshooting path
Correlation ID → search Application Insights (`traces | where message contains "cid=<id>"`) → open the matching flow run → open the SharePoint item filtered by CorrelationId.
