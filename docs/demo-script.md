# Demo script (about 8 minutes)

> Rehearse only after you have built it. If a part isn't deployed, say so and show the artifact instead. Do not present designs as running systems.

## Setup before the demo
- Two browser profiles: `sam.staff` (Teams) and `ada.admin` (Teams)
- A SharePoint list view of Equipment Requests; Function App log stream (or App Insights) open
- A terminal with `pytest` ready

## Script
| Min | Say / do | Shows |
|---|---|---|
| 0:00 | "This is a fictional clinic assistant. No real data. Here's the architecture." Show `architecture-diagram.mmd` | Components and why each exists |
| 1:00 | **Staff** asks: "How early must I report an absence?" → grounded answer with citation | Module 1 |
| 1:45 | Staff asks: "What's the dress code?" → "I couldn't find that…" | No invention |
| 2:15 | Staff asks: "What salary band is a department lead?" → not found | Module 4 negative |
| 2:45 | **Admin** asks the same → answer + citation | Module 4 positive control |
| 3:30 | "Prompts aren't security: the staff user doesn't get it because SharePoint never returned it." Show the library permissions page | Defense in depth |
| 4:00 | **Staff**: "I need three laptops for the outpatient department." Fill in details, confirm | Module 2 |
| 5:15 | Show request ID in chat, the list item, and the flow run | Workflow end to end |
| 5:45 | Request 11 laptops → rejected with reason. Show function's 422 in the flow run | Validation and error handling |
| 6:30 | Turn off the Function App (or break the key), submit again → graceful failure with reference code; find that ID in Application Insights | Error handling and traceability |
| 7:15 | Terminal: `pytest` → 45 passed. Open `docs/limitations.md` | Honesty about scope |
| 7:45 | Wrap-up: next steps (approval flow, Entra auth, Purview) | |

## Fallback if live demo fails
Show recorded screen capture/screenshots from your own test run, and the test report. Never claim it ran live if it did not.
