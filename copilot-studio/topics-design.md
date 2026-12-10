# Topics design

> Status: 📝 design · 🧪 build and test in Copilot Studio. Node names are descriptive; Copilot Studio UI labels change between releases, so follow current docs for exact clicks.

## Topic map
| Topic | Trigger | Purpose |
|---|---|---|
| **Equipment Request** (custom) | Description: "User wants to request, order or get new equipment such as laptops, monitors or printers" plus phrases: *I need laptops*, *request equipment*, *order a monitor* | Collect → validate → confirm → submit |
| **Knowledge fallback** | Built-in *Conversational boosting* / Fallback | Generative answers from SharePoint |
| **Goodbye / Thank you** | Built-in | Close politely |
| **On Error** (system) | Built-in | Friendly message + correlation ID |
| **Escalate** | Built-in, edited | Point to IT Support / Operations Manager |

## Equipment Request topic: step by step

```
Trigger
 └─ 1. Message: "I can help with that. I'll ask a few quick questions."
 └─ 2. Question (Entity: Person name, "Name of requester") → Var.RequesterName
        (pre-fill suggestion = System.User.DisplayName; user may correct)
 └─ 3. Question (Closed-list entity DepartmentEntity) → Var.Department
 └─ 4. Question (Closed-list entity EquipmentTypeEntity) → Var.EquipmentType
 └─ 5. Question (Number) → Var.Quantity       [reprompt 2x on invalid]
 └─ 6. Condition: Quantity < 1 or > 20 ?  → Message "Please enter 1–20" → go to 5
 └─ 7. Question (Text) → Var.Justification
 └─ 8. Condition: Length(Justification) < 10 ? → ask for more detail → go to 7
 └─ 9. Message: summary card + Question "Submit this request?" [Yes] [No, change something] [Cancel]
 └─10. Condition: Yes
        └─ Action: Call flow "Submit Equipment Request"
              inputs: requesterName, department, equipmentType, quantity, justification, submittedByUPN (= System.User.Email or UPN), correlationId
              outputs: outcome (created | invalid | error), requestId, status, approvalRequired, errorMessage, correlationId
        └─ Condition on outcome:
              created → Message: "Done. Request {requestId} is {status}." + approval note if required
              invalid → Message: errorMessage (field-level reasons) → ask which field to fix → loop
              error   → Message: "I couldn't submit that. Reference {correlationId}. Please try again later or contact IT Support."
 └─11. Condition: Cancel → Message "No problem, nothing was submitted." → End topic
```

## Entities
- `DepartmentEntity` (closed list): Outpatient, Radiology, Laboratory, Pharmacy, Front Desk, Nursing, Administration, IT Support (+ synonyms, e.g. "OPD" → Outpatient)
- `EquipmentTypeEntity` (closed list): Laptop, Desktop, Monitor, Tablet, Printer, Label Printer, Headset, Docking Station (+ synonyms such as "laptops", "computer")

## Slot filling from the opening sentence
"I need three laptops for the outpatient department" lets the agent pre-fill Quantity=3, EquipmentType=Laptop, Department=Outpatient; it must then ask only for the remaining fields (name, justification). Test this explicitly.

## Client-side vs. server-side validation
The topic checks only for user experience (steps 6, 8). **The Azure Function is authoritative.** The topic's limit (1–20) is intentionally looser than per-type limits; the function applies the exact per-type maximum.

## Error handling inside the topic
- Every flow call is followed by a condition on `outcome`; the agent never assumes success.
- Flow timeout/ failure → the flow's catch scope still returns a structured response, so the topic gets `outcome = error` instead of an unhandled exception.
- Unhandled exceptions fall to the **On Error** system topic, which should show the conversation/correlation ID.

## Sample dialogue
> **User:** I need three laptops for the outpatient department.
> **Agent:** Happy to help. What name should I put on the request? (suggested: *Sam Staff*)
> **User:** Sam Staff
> **Agent:** What's the business reason for the request?
> **User:** Replacing three laptops that no longer receive updates.
> **Agent:** Please confirm: 3 × Laptop for Outpatient, requester Sam Staff, reason "Replacing three laptops that no longer receive updates." Submit? **[Yes] [Change] [Cancel]**
> **User:** Yes
> **Agent:** Done. Request EQ-20261209-0007 is **Submitted**.
