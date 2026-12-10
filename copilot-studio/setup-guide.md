# Copilot Studio setup guide (manual)

> I (the author of this repo) could not access a Microsoft tenant, so none of this has been executed. UI labels shift between releases; use this as a map and cross-check with the current Microsoft Learn docs.

## Prerequisites
- [ ] Tenant with Entra ID, SharePoint, Teams (see `architecture/architecture.md` §4)
- [ ] Copilot Studio trial or license for your maker account
- [ ] SharePoint site and libraries created and populated (`sharepoint/`)
- [ ] Two test users in the two groups (`sharepoint/permissions-design.md`)
- [ ] Flow built and tested (`power-automate/equipment-request-flow.md`) before wiring it into the topic

## Steps
1. **Open Copilot Studio** (copilotstudio.microsoft.com), choose the right **environment** (a Developer or dedicated environment, not the shared default, if you can).
2. **Create agent** → name *Northbridge Clinic Assistant* → paste description and instructions from `agent-instructions.md`.
3. **Settings → Generative AI**: turn off general knowledge and web search; set content moderation high.
4. **Settings → Security → Authentication**: choose *Authenticate with Microsoft*; require sign-in.
5. **Knowledge → Add knowledge → SharePoint**: add the General Procedures URL; then (per the demo plan) the Restricted Administration URL. Wait until the status shows ready.
6. **Test in the test pane** *as yourself* (the maker). Note: the maker is often an admin, so this does **not** prove staff restrictions. Use the real channel with the staff test user for security tests.
7. **Create entities** (`topics-design.md`).
8. **Create the Equipment Request topic** following the node list; add the flow action after the flow exists.
9. **Customise On Error** to surface a correlation ID.
10. **Publish** the agent.
11. **Channels → Microsoft Teams** → turn on; use the install link as each test user (admin approval may be required). If Teams is not available, use the demo website channel; confirm authentication works there.
12. Run `tests/test-cases.md` in order and record results.

## Common issues to look for
| Symptom | Likely cause |
|---|---|
| Agent says it cannot find anything | Indexing not finished, or knowledge source URL scope wrong |
| Staff user sees admin answers | Authentication off/maker-in-test-pane, org-wide group still on the site, a sharing link, or library inheriting from site |
| Flow action missing from topic | Flow not in the same environment/solution, or license lacks flows |
| Premium connector warning | Custom connector/HTTP needs a premium license |
