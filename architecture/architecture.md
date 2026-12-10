# Architecture

> Status legend used across this repository
> ✅ **Implemented and tested in this repo** (Python code, unit tests, sample data) ·
> 📝 **Designed / documented only** (you must build it in your tenant) ·
> 🧪 **Requires a real Microsoft tenant to verify** (cannot be proven by local tests)

Diagram source: [`architecture-diagram.mmd`](architecture-diagram.mmd) (renders on GitHub, or paste into https://mermaid.live). It has not been rendered by the author of this repo yet; if GitHub shows a syntax error, fix it there first.

## 1. The components and what each is *for*

| Component | Role | Interview one-liner | Status |
|---|---|---|---|
| **Microsoft Entra ID** | Identity provider. Holds users and security groups. | "Every access decision traces back to who you are in Entra." | 📝🧪 |
| **Copilot Studio agent** | Conversation layer: understands intent, runs topics, generates grounded answers. | "It orchestrates; it does not enforce security." | 📝🧪 |
| **SharePoint libraries** | Source of truth for documents *and* the access-control boundary. | "Permissions live on the content, not in the prompt." | 📝🧪 |
| **SharePoint List** | Stores mock equipment requests (cheaper than Dataverse for a demo). | "Standard connector, no premium license." | 📝🧪 |
| **Power Automate flow** | Orchestrates the business process with error handling. | "Low-code glue with explicit try/catch scopes." | 📝🧪 (design in `power-automate/`) |
| **Azure Function (Python)** | Authoritative validation and business rules. | "Code I can unit-test and version-control." | ✅ code + 45 tests · 🧪 deployment |
| **Custom connector / HTTP** | Gives Power Automate a typed, reusable way to call the function. | "A custom connector is a OpenAPI wrapper with an auth scheme." | 📝🧪 |
| **Application Insights** | Observability. | "Correlation IDs let me trace one request end to end." | 📝🧪 |

## 2. Request flows

### A. Knowledge question
1. User signs in to Teams; the agent receives the user's identity (SSO).
2. The agent sends the question to **generative answers** over the configured SharePoint knowledge source.
3. Retrieval is performed **as the signed-in user** against SharePoint/Microsoft Search, so documents the user cannot open should not be returned. *(Documented Microsoft behaviour; you must verify it with the tests in `security/security-test-plan.md`.)*
4. The agent answers only from retrieved passages and shows citations; if nothing relevant is found it says so.

### B. Equipment request
1. User: "I need three laptops for Outpatient."
2. Topic extracts entities, asks for missing slots, does light client-side checks (friendly UX).
3. Agent shows a summary and asks **confirm / cancel**.
4. On confirm, the agent calls the **flow**, passing the five fields plus the signed-in user's UPN.
5. Flow calls the **Azure Function** (authoritative validation).
   - `422` → flow returns the field errors; the agent explains and re-asks.
   - `200` → flow creates the SharePoint list item, builds the request ID, updates the item, returns `{requestId, status}`.
   - any other failure → catch scope logs, returns a generic failure plus a correlation ID.
6. Agent reports the result.

## 3. Key design decisions (be ready to defend these)

1. **Validate twice, trust once.** The topic validates for user experience; the function validates for correctness. A client (or a prompt-injected agent) can never be trusted to enforce rules.
2. **Request ID comes from the SharePoint item ID**, formatted `EQ-YYYYMMDD-NNNN` after creation. Generating "max+1" inside the flow races under concurrency; the list's own auto-increment ID cannot.
3. **Store the authenticated identity, not just the typed name.** The requester name is collected (it is a requirement), but `SubmittedByUPN` is taken from the signed-in user so audit records cannot be spoofed by typing someone else's name.
4. **Access control is enforced by SharePoint, not by prompt.** Agent instructions reduce accidental disclosure; they do not stop a determined user. See `sharepoint/permissions-design.md`.
5. **Separate restricted content into its own library with unique permissions** (or, stronger, its own site) so that one mistaken sharing link cannot expose it.
6. **No secrets in code.** Function key / OAuth settings live in Azure App Settings (Key Vault references recommended) and in the connector connection, never in the repository.
7. **Logs carry correlation IDs, error codes and non-identifying fields only.** Names and free text are not logged (tested).
8. **Tiered MVP** so you are not blocked by licensing (below).

## 4. Licensing and account constraints (verified Dec 2026 — re-check before you start)

These terms change. Treat this table as a research summary, not a guarantee.

| Need | What it requires | Free / trial options | Caveats |
|---|---|---|---|
| Entra ID tenant, SharePoint Online, Teams | A Microsoft 365 tenant | **Microsoft 365 Developer Program E5 sandbox** — *eligibility-based*: Microsoft documents it for Visual Studio Professional/Enterprise subscribers and certain partner programs (ISV Success / AI Cloud Partner). Many individuals report "You don't currently qualify." Otherwise use a **Microsoft 365 business/enterprise trial** (time-limited). | Do not assume the sandbox is available to you. Check your Developer Program dashboard. |
| Copilot Studio | Copilot Studio license or trial | Free **trial** (Microsoft docs have described 30 or 60 days with an extension; check the sign-up page). A limited free "lite" experience exists but grounds on **web** knowledge only. | Tenant admins can disable self-service trial sign-up. Usage is metered in **Copilot Credits**. |
| Power Automate flow called by the agent | Flows in the Copilot Studio context | Included with a Copilot Studio standalone subscription/trial; **not available** with the "Teams plan" license. | Check your environment type. |
| **Custom connector / HTTP action** | **Premium** capability | Power Automate **trial** (docs: 90 days) or Copilot Studio trial license. Free **Power Apps Developer Plan** gives a personal Developer environment (Dataverse included) for building. | Premium actions can consume Copilot Credits. |
| SharePoint list | Standard connector | Included with Microsoft 365 | None |
| Azure Functions | Azure subscription | **Azure free account** + Functions Consumption/Flex free grant | Credit card required for sign-up; set a budget alert. |
| Teams channel | Microsoft 365 with Teams | Included in tenant | Needs admin approval to publish org-wide. |
| Test users (staff & admin) | Licensed users in the tenant | Sandbox includes sample users; trial tenants have limited licenses | Each test user needs enough license to sign in to Teams/SharePoint. |

### Tiered build plan (so licensing never blocks you)
- **Tier 1 – Knowledge + security only (lowest licensing).** Modules 1 and 4: SharePoint + Copilot Studio.
- **Tier 2 – Workflow without Azure.** Add the flow + SharePoint list using **standard connectors only**; put validation rules in flow conditions. Demonstrates Module 2, not Module 3.
- **Tier 3 – Full architecture.** Add the Azure Function and custom connector (premium). This is the target for the interview.

## 5. What is *not* shown here
No real deployment, tenant screenshots or live test results are included. After you build it, add your own evidence (screenshots, run history, the filled test report from `tests/test-cases.md`).
