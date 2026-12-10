# SharePoint design

## Site
**Name:** Clinic Operations (Team site, or Communication site) — URL `/sites/ClinicOperations` 📝🧪

## Libraries
| Library | Contents | Permission model | Metadata columns |
|---|---|---|---|
| **General Procedures** | `GEN-001` … `GEN-006` | Inherits site permissions: Staff group = Read, Admins = Edit | DocumentID, Owner, Version, EffectiveDate, Classification=General |
| **Restricted Administration** | `RES-001` … `RES-004` | **Unique permissions**: only Admins group (Read/Edit). Site Members/Visitors removed. | same, Classification=Restricted |

## List
**Equipment Requests** (Standard connectors only)

| Column | Type | Notes |
|---|---|---|
| Title | Single line | Holds the request ID (`EQ-YYYYMMDD-NNNN`), set by the flow after creation |
| RequesterName | Single line | As typed by the user (not trusted for audit) |
| SubmittedByUPN | Single line | From the authenticated user |
| Department | Choice | Outpatient, Radiology, Laboratory, Pharmacy, Front Desk, Nursing, Administration, IT Support |
| EquipmentType | Choice | Laptop, Desktop, Monitor, Tablet, Printer, Label Printer, Headset, Docking Station |
| Quantity | Number | Whole number, min 1 |
| Justification | Multiple lines (plain text) | Max 500 chars |
| Status | Choice | Submitted, Pending Approval, Approved, Ordered, Delivered, Rejected |
| ApprovalRequired | Yes/No | From function response |
| CorrelationId | Single line | For tracing across flow + function logs |

List permissions: staff may **create** and **view their own** items (enable *item-level permissions*: "Read items that were created by the user"), admins see all.

## Uploading the samples
1. `python tools/md_to_docx.py` creates `build/docx/general` and `build/docx/restricted`.
2. Upload each folder to the matching library. **Verify the library you are in before uploading restricted files.**
3. Fill metadata columns.
4. Wait for indexing before testing (see `security/security-test-plan.md`).
