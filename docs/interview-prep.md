# Interview prep: defend the architecture

## 30-second pitch
"I built a fictional-clinic assistant on Copilot Studio. Knowledge comes from SharePoint libraries with Entra-group permissions; a Power Automate flow handles equipment requests and calls a Python Azure Function for authoritative validation through a custom connector. I focused on security and failure modes: permissions enforced at the data layer, correlation IDs, no PII in logs, and a test plan with canary strings. I'm explicit about what I verified locally and what must be tested in a tenant."

## Questions you should be able to answer
**Why not rely on the system prompt to hide admin documents?**
Prompts are probabilistic and can be bypassed by injection or mistakes. Authorization must be enforced by the data layer: if SharePoint never returns the document, the model can't leak it.

**How does Copilot respect SharePoint permissions?**
With user authentication, retrieval uses the signed-in user's access, so content they can't open isn't returned. Caveats: indexing/permission-propagation delay, sharing links, over-broad groups, and the maker's test pane not representing a staff user. Verify it with tests, as in the test plan.

**Why Azure Function instead of validating in the flow?**
Testable, versioned code; reusable by other clients; real HTTP semantics; richer logic; separation between orchestration and business rules.

**Why a custom connector rather than HTTP?**
Typed, reusable action; DLP governance; secrets live in the connection. Both are premium.

**How do you handle failures in Power Automate?**
Scopes as try/catch with run-after, one response action at the end, pessimistic default outcome, retries only where safe, idempotency via correlation ID, alerts with run link.

**How do you prevent duplicate requests / IDs?**
Idempotency check on CorrelationId; request ID derived from SharePoint item ID.

**What would you change for production?**
Entra auth on the function, Key Vault/managed identity, solutions across Dev/Test/Prod, Purview DLP, approval workflow, monitoring/alerts, separate agents for staff vs. admin, formal evaluation.

**What did you not verify?**
Be direct: everything requiring a tenant (see `docs/limitations.md`) until you've run it.

## Pitfalls to avoid
- Don't say "I deployed it" unless you did.
- Don't claim compliance (HIPAA/GDPR); say it's a fictional demo.
- Don't treat the maker's test pane results as proof of permission enforcement.
