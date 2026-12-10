# Secure Clinic AI Assistant (Microsoft Copilot Studio)

A portfolio project: an internal AI assistant for a **fictional** healthcare clinic that answers questions from approved SharePoint documents and submits equipment requests through Power Automate and a Python Azure Function — with an explicit focus on **permissions, error handling, and honest testing**.

> **No real patient data is used anywhere.** All organisations, people, documents, and numbers are synthetic.

## Honest status

| Area | Status |
|---|---|
| Azure Function (Python): validation, status codes, logging, tests | ✅ **Implemented. 45 automated tests pass** (`cd azure-function && python -m pytest`) |
| Sample documents (6 general, 4 restricted with canary strings), docx converter | ✅ Implemented and tested |
| Copilot Studio agent, topics, instructions | 📝 Designed; **must be built** in your tenant |
| SharePoint site, libraries, permissions | 📝 Designed; **must be built** |
| Power Automate flow | 📝 Designed with exact expressions (`flow-design.json` is a spec, **not importable**) |
| Custom connector | 📝 Valid OpenAPI 2.0 file; **not imported** anywhere |
| Azure deployment | 📝 Commands documented; **not run** |
| Permission enforcement by Copilot/SharePoint | 🧪 **Unverified.** Test plan provided, all results blank |

Details: [`docs/limitations.md`](docs/limitations.md). Replace the 📝/🧪 marks with evidence as you build.

## Architecture in one picture
`Teams/web → Copilot Studio agent → (knowledge) SharePoint libraries [Entra-group permissions]` and `agent → Power Automate flow → custom connector → Azure Function → SharePoint list`.
Diagram: [`architecture/architecture-diagram.mmd`](architecture/architecture-diagram.mmd) · Explanation, licensing table, and design decisions: [`architecture/architecture.md`](architecture/architecture.md)

## Quick start (no Microsoft account needed)
```bash
cd azure-function
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python -m pytest -v            # 45 passed
python ../tools/md_to_docx.py  # builds build/docx/{general,restricted} for SharePoint upload
```

## Build it in your tenant (suggested order, ~1–2 days for the MVP)
1. **Check licensing** → [`architecture/architecture.md` §4](architecture/architecture.md). The M365 Developer sandbox is eligibility-based; the Copilot Studio trial is time-limited; custom connectors/HTTP are premium.
2. **Tier 1 (knowledge + security):** [`sharepoint/`](sharepoint) then [`copilot-studio/setup-guide.md`](copilot-studio/setup-guide.md); run the security tests.
3. **Tier 2 (workflow, standard connectors):** [`power-automate/`](power-automate).
4. **Tier 3 (full):** deploy the function ([`docs/deployment-guide.md`](docs/deployment-guide.md)), create the [custom connector](custom-connector/connector-design.md).
5. Run [`tests/test-cases.md`](tests/test-cases.md), fill in the report, add screenshots.
6. Rehearse [`docs/demo-script.md`](docs/demo-script.md) and [`docs/interview-prep.md`](docs/interview-prep.md).

## Repository map
| Path | Contents |
|---|---|
| `architecture/` | Architecture, licensing, decisions, Mermaid diagram |
| `copilot-studio/` | Agent instructions, topics, knowledge sources, setup guide |
| `sharepoint/` | Library/list design, permissions design, **sample documents** |
| `power-automate/` | Flow design (try/catch), expressions, error handling |
| `azure-function/` | `function_app.py`, `validation.py`, tests, config |
| `custom-connector/` | Connector design + OpenAPI definition |
| `security/` | Threat model, security test plan |
| `tests/` | Test cases and report template |
| `docs/` | Deployment, demo script, limitations, interview prep |
| `tools/` | Markdown → docx converter |

## Key ideas this project demonstrates
- **Authorization lives in the data layer**, not the prompt. Canary strings in restricted docs make leaks objectively detectable.
- **Validate twice, trust once**: friendly checks in the agent, authoritative checks in code.
- **Fail safely and truthfully**: pessimistic defaults, single response path, correlation IDs, no false "submitted".
- **Privacy-aware logging** (tested): no names or free text in logs.
- **Honest verification**: clear separation of what is tested here versus what needs a tenant.
