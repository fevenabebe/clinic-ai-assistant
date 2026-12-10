# Knowledge sources

> Status: 📝 configuration · 🧪 requires tenant

## Configured sources
| Source | URL pattern | Intended audience | Notes |
|---|---|---|---|
| General Procedures library | `https://<tenant>.sharepoint.com/sites/ClinicOperations/General%20Procedures` | All staff | Primary source |
| Restricted Administration library | `https://<tenant>.sharepoint.com/sites/ClinicOperations/Restricted%20Administration` | Admins only | See "Do I add the restricted library?" below |

## Do I add the restricted library as a knowledge source?
Yes — **on purpose**, for the security demonstration. The point of Module 4 is to show that the *same agent* returns admin content to an administrator and nothing to a staff member, because SharePoint decides, not the prompt. If you prefer a conservative setup, ship two agents (staff agent without the restricted source, admin agent with it); this is the safer production pattern because even a retrieval bug cannot leak what was never connected.

## Supported content
Use `.docx`/`.pdf` (convert with `python tools/md_to_docx.py`). Keep documents under the size limits in current Copilot Studio documentation. Keep one topic per document and clear headings; retrieval quality depends on this.

## Behaviours to know
- **Indexing delay:** new or changed files may take time to appear. Wait and retest rather than assuming failure.
- **Permission changes** may also take time to propagate.
- **Citations** link to the source documents when available. Verify that links open only for authorised users.
- **Scope:** specifying a library/folder URL is narrower than adding a whole site.
- **Generative answers vs. topics:** policy questions go to knowledge; the equipment request is a deterministic topic.

## Quality checklist
- [ ] Every document has an ID, owner and effective date at the top
- [ ] No duplicated or contradictory policies
- [ ] No real data. Every sample is marked FICTIONAL
