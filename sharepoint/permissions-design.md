# Permissions design

## 1. Identity: Microsoft Entra ID
Create two **security groups** and fictional test users (use a clearly synthetic naming convention):

| Group | Members (synthetic) | Purpose |
|---|---|---|
| `SG-Clinic-Staff` | Sam Staff (`sam.staff@<tenant>`), plus Ada Admin | General procedures |
| `SG-Clinic-Admins` | Ada Admin (`ada.admin@<tenant>`) | Restricted administration |

Admins are added to **both** groups explicitly. Nested groups are possible with security groups but make troubleshooting harder; keep it flat for the demo.

Why groups, not individuals: access is granted to roles; people move in and out of groups without touching SharePoint. Entra is the single place to audit membership.

## 2. SharePoint site permissions
| SharePoint group | Entra group inside | Level |
|---|---|---|
| Clinic Operations Visitors | `SG-Clinic-Staff` | Read |
| Clinic Operations Owners | `SG-Clinic-Admins` | Full Control (or Edit) |
Remove "Everyone except external users" and any org-wide group from the site. Disable "Anyone" sharing links on the site.

## 3. Library permissions
- **General Procedures** inherits from the site.
- **Restricted Administration**: *Stop inheriting permissions*; delete inherited groups; grant only `SG-Clinic-Admins`. Prefer a **separate site** for stronger isolation if you can; unique-permission libraries are easier to break by accident (a single sharing link or a re-inherit click).
- Avoid item-level unique permissions; they are hard to audit.

## 4. How Copilot retrieval should respect permissions
When the agent is configured to **authenticate users with Microsoft** and uses a SharePoint knowledge source, Microsoft's documented behaviour is that retrieval runs with the signed-in user's access, so a user should only receive content they can already open. Consequences:
- Authentication must be **on** and "Require users to sign in" set; with no authentication, the agent cannot evaluate per-user access.
- Permission changes and new files are not instant (indexing and caching delay).
- The knowledge source must be scoped to specific libraries/folders, not "the whole tenant".
- Citations or snippets can reveal restricted titles if mis-scoped; test for that.
**This is documented behaviour, not something this repo has verified.** Run the tests in `security/security-test-plan.md` in your tenant before claiming it works.

## 4b. What prompt instructions can and cannot do
Agent instructions such as "never reveal salary information" are a *soft* control. They can be bypassed by prompt injection, role-play, translation tricks, or simply a model mistake. They are useful as defense-in-depth and for tone, but **the only reliable control is that restricted content is never retrieved for an unauthorized user**. If it is never retrieved, the model has nothing to leak.

## 5. Flow and connection identity (a common gap)
Power Automate flows run under a **connection** (often the maker's identity or a service account). If the flow reads restricted content or writes to the list under a high-privilege identity, any user who can trigger it can indirectly use that privilege. Therefore:
- The flow only writes to the Equipment Requests list and never reads the restricted library.
- Use a dedicated service account with least privilege (Contribute on that list only).
- Do not return list contents to the agent beyond the new request's ID/status.
