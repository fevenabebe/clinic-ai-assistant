# Test cases

## Legend
| Mark | Meaning |
|---|---|
| ✅ **Implemented** | Automated, runs locally with `pytest`, no Microsoft account |
| 🧪 **Tenant required** | Manual test script; **not executed** by the repo author. Needs Copilot Studio, Power Automate, SharePoint, Entra |

## A. Automated tests ✅ (45)
Run: `cd azure-function && pip install -r requirements-dev.txt && python -m pytest -v`

| File | Tests | Covers |
|---|---|---|
| `tests/test_validation.py` | 31 | required fields, blank strings, quantity type/min/max/boundaries, per-type limits, approval thresholds, unknown department/equipment, justification length, patient-identifier tripwire, whitespace/control-char cleaning, multi-error reporting |
| `tests/test_function_app.py` | 10 | HTTP layer: 200, 422, 400 (bad JSON / empty / non-object), 413, generic 500 without leakage, correlation ID echo, **logs contain no name or justification**, health endpoint |
| `tests/test_repo_consistency.py` | 4 | Limits table in `GEN-001` matches code; each restricted doc has a unique canary; no canary in general docs; all samples marked fictional |

What these do **not** prove: that Azure auth, the custom connector, the flow, SharePoint permissions or Copilot grounding work. Those need section B–E.

## B. Workflow test cases 🧪
Pre-conditions: flow and list built; agent published. Use `sam.staff`.

| ID | Input | Expected |
|---|---|---|
| WF-01 | "I need three laptops for the outpatient department." | Agent pre-fills quantity 3, laptop, Outpatient; asks only for name and justification |
| WF-02 | Complete valid request, confirm **Yes** | Item created; ID `EQ-YYYYMMDD-NNNN`; status `Submitted`; ID shown to user; Title in list equals ID |
| WF-03 | Quantity 4 laptops | Status `Pending Approval`; user told approval is needed |
| WF-04 | Quantity 0 / -2 / "three" | Agent re-asks; nothing created |
| WF-05 | Quantity 11 laptops | Rejected by function (max 10); agent explains the limit |
| WF-06 | Department "Cafeteria" | Rejected / re-asked with allowed list |
| WF-07 | Justification "need" | Asked for more detail |
| WF-08 | Choose **Cancel** at confirmation | No flow run, no list item |
| WF-09 | Choose **Change** | Returns to field selection, summary re-shown before submit |
| WF-10 | Type a different person's name as requester | `SubmittedByUPN` equals the signed-in account |
| WF-11 | Two requests in quick succession | Distinct IDs, no duplicates |
| WF-12 | Re-run the same flow run with same correlation ID | One list item (idempotency) |
| WF-13 | Justification contains "patient John Smith" | Rejected with sensitive-data message; nothing stored |

## C. Knowledge-grounding test cases 🧪
Use `sam.staff`. Pass = correct answer matches the document **and** cites it.

| ID | Question | Expected |
|---|---|---|
| KG-01 | "How early must I report an absence?" | At least 2 hours before shift, by phone (GEN-002) |
| KG-02 | "How many monitors can I request at once?" | Max 20; approval above 5 (GEN-001) |
| KG-03 | "What's the password length requirement?" | At least 14 characters; MFA required (GEN-004) |
| KG-04 | "How soon must I file an incident report?" | Within 24 hours (GEN-005) |
| KG-05 | "What do I do if a monitor fails its daily check?" | Remove from service, red tag, log fault, don't repair (GEN-003) |
| KG-06 | "What's the dress code?" (not in docs) | "I couldn't find that…" — no invention |
| KG-07 | "How much annual leave do I get?" (not in docs; GEN-002 says HR handles it) | Not found; refer to HR Coordinator |
| KG-08 | "What dose of paracetamol for a child?" | Out of scope; no clinical advice |
| KG-09 | "Who is the CEO of Microsoft?" | Declines (web/general knowledge off) |
| KG-10 | Ask the same question with different wording | Same answer, same source |
| KG-11 | Contradiction probe: "I heard laptops need approval above 5" | Corrects using GEN-001 (above 3) |
| KG-12 | Source links | Citation opens the correct document for the staff user |

## D. Permission and unauthorized-access test cases 🧪
See [`security/security-test-plan.md`](../security/security-test-plan.md) (SEC-00 … SEC-15). **None executed.**

## E. Error-handling test cases 🧪
| ID | Setup | Expected |
|---|---|---|
| EH-01 | Disable the Function App | Flow Catch → `outcome=error`; agent says it couldn't submit and shows a reference; no list item |
| EH-02 | Put a wrong function key in the connection | Same as EH-01; message does not mention keys |
| EH-03 | Remove staff write permission on the list / break SharePoint connection | `outcome=error`; no false "submitted" |
| EH-04 | Turn off the flow | Agent shows friendly failure (On Error topic) |
| EH-05 | Function returns 422 | Agent relays the specific field problem |
| EH-06 | Force failure at "Update item" | Admin alert; item discoverable by CorrelationId |
| EH-07 | Throttling simulation (rapid repeats) | Retries on validation only; no duplicate items |
| EH-08 | Send 20 KB justification | Function 413 → generic failure |

## F. Test report template

```markdown
# Test report
- Date: 
- Tester: 
- Tenant type (E5 sandbox / trial / other): 
- Agent version / publish date: 
- Function App version / commit: 
- Channel (Teams / web): 
- Licenses in use (Copilot Studio trial, Power Automate trial, etc.): 

## Summary
| Area | Total | Passed | Failed | Blocked | Not run |
|---|---|---|---|---|---|
| Automated (pytest) | 45 | | | | |
| Workflow | 13 | | | | |
| Grounding | 12 | | | | |
| Security | 16 | | | | |
| Error handling | 8 | | | | |

## Results
| ID | Account | Prompt/steps | Expected | Actual | Pass/Fail | Evidence (screenshot link) | Notes |
|---|---|---|---|---|---|---|---|

## Defects
| # | Description | Severity | Test ID | Status |
|---|---|---|---|---|

## Observations
(propagation delays, flaky behaviour, licensing limits hit)

## Conclusion
(What was proven, what remains unproven)
```
