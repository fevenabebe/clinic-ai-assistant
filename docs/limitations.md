# Limitations (read this before presenting the project)

## What was verified vs. not
| Claim | Verified? | How |
|---|---|---|
| Validation rules behave as specified | ✅ Yes | 31 unit tests |
| HTTP status codes, error shapes, correlation ID, 500 doesn't leak | ✅ Yes | 10 HTTP-layer tests using real `azure.functions` request objects |
| Logs omit names/justifications | ✅ Yes (for the paths tested) | caplog test |
| Docs ↔ code business rules agree | ✅ Yes | consistency test |
| Function runs inside the Azure Functions host (`func start`) | ❌ Not run | Core Tools unavailable where this was written |
| Deployment to Azure | ❌ No | No Azure subscription |
| Copilot Studio agent, topics, grounding | ❌ No | No tenant |
| Power Automate flow | ❌ No | No tenant; `flow-design.json` is a design spec, **not** an importable export |
| Custom connector import | ❌ No | The swagger is valid JSON; not imported into Power Platform |
| SharePoint/Copilot permission enforcement | ❌ **No** | See `security/security-test-plan.md` — all results blank |
| Mermaid diagram renders | ❌ Not rendered | Check on GitHub |

## Technical limitations
- **Patient-identifier tripwire is crude.** The regexes catch obvious patterns (SSN-like, "MRN 123456", "patient First Last"). They miss most real-world identifiers and produce false positives/negatives. Real DLP needs Microsoft Purview sensitivity labels / DLP policies and training. Never rely on it for compliance.
- **Business rules are hard-coded** for the demo. Production should read them from configuration or a data store.
- **Function key auth** is acceptable for a demo; production should use Entra ID authentication, private networking and Key Vault.
- **No approval workflow** is implemented. The demo marks requests `Pending Approval`; the admin approval flow is an enhancement.
- **SharePoint List** is used instead of Dataverse; it lacks relational integrity and row-level security beyond item-level permissions.
- **Licensing:** the Microsoft 365 E5 developer sandbox is eligibility-based; the Copilot Studio trial is time-limited and may be disabled by an admin; premium connector use needs a premium licence/trial. Re-check current terms.
- **Copilot behaviour** is non-deterministic. Passing a grounding test once does not guarantee future answers; rerun tests after changes to documents, instructions, or platform updates.
- **Healthcare context:** this is a fictional operations demo. It is not HIPAA/GDPR-compliant by construction and has had no compliance review. No real patient data is used or should ever be used.

## Optional enhancements
1. Admin approval flow using Approvals (Teams adaptive card)
2. Move rules to Azure App Configuration; add `/rules` endpoint
3. Entra ID auth on the Function (App Service Authentication) + managed identity + Key Vault
4. Application Insights dashboards and alerts on error rate
5. Separate staff and admin agents
6. Purview sensitivity labels and DLP policies on the libraries
7. CI pipeline (GitHub Actions) and `azd`/Bicep infrastructure as code
8. Dataverse table with row-level security instead of a SharePoint list
9. Automated agent evaluation (Copilot Studio test sets / Agent evaluation) when available in your tenant
