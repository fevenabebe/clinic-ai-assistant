"""Pure validation logic for equipment requests.

Deliberately free of Azure imports so it can be unit-tested and reused
(for example, from a FastAPI service) without the Functions runtime.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

# Fictional business rules. In production these would live in configuration
# (App Settings / App Configuration), not in code.
ALLOWED_DEPARTMENTS = {
    "Outpatient", "Radiology", "Laboratory", "Pharmacy",
    "Front Desk", "Nursing", "Administration", "IT Support",
}

# equipment type -> (max quantity per single request, needs_approval_above)
EQUIPMENT_RULES: dict[str, tuple[int, int]] = {
    "Laptop": (10, 3),
    "Desktop": (10, 3),
    "Monitor": (20, 5),
    "Tablet": (10, 2),
    "Printer": (3, 1),
    "Label Printer": (5, 2),
    "Headset": (20, 10),
    "Docking Station": (15, 5),
}

MIN_JUSTIFICATION = 10
MAX_JUSTIFICATION = 500
MIN_NAME = 2
MAX_NAME = 80

# Guardrail: this system must never receive patient data. These patterns are a
# coarse tripwire, NOT a DLP solution (see docs/limitations.md).
_SENSITIVE_PATTERNS = [
    re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),                 # SSN-like
    re.compile(r"\bMRN[\s:#-]*\d{4,}\b", re.IGNORECASE),  # medical record number
    re.compile(r"\b(?:patient|pt)\s+[A-Z][a-z]+\s+[A-Z][a-z]+\b"),  # "patient John Smith"
]


@dataclass
class ValidationError:
    field: str
    code: str
    message: str

    def to_dict(self) -> dict[str, str]:
        return {"field": self.field, "code": self.code, "message": self.message}


@dataclass
class ValidationResult:
    errors: list[ValidationError] = field(default_factory=list)
    normalized: dict[str, Any] = field(default_factory=dict)
    approval_required: bool = False
    approval_reason: str | None = None

    @property
    def is_valid(self) -> bool:
        return not self.errors


def _clean_str(value: Any) -> str | None:
    if isinstance(value, str):
        # collapse whitespace, strip control characters
        return re.sub(r"\s+", " ", re.sub(r"[\x00-\x1f\x7f]", " ", value)).strip()
    return None


def _coerce_quantity(value: Any) -> int | None:
    """Accept ints and integer-like strings (Power Automate often sends text).

    bool is rejected explicitly because isinstance(True, int) is True in Python.
    """
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, str) and re.fullmatch(r"\s*-?\d+\s*", value):
        return int(value)
    return None


def _match_allowed(value: str, allowed: set[str]) -> str | None:
    lookup = {a.casefold(): a for a in allowed}
    return lookup.get(value.casefold())


def validate_equipment_request(payload: dict[str, Any]) -> ValidationResult:
    result = ValidationResult()
    errs = result.errors

    # --- required fields --------------------------------------------------
    required = ["requesterName", "department", "equipmentType", "quantity", "justification"]
    for name in required:
        v = payload.get(name)
        if v is None or (isinstance(v, str) and not v.strip()):
            errs.append(ValidationError(name, "required", f"{name} is required."))

    # --- requesterName ----------------------------------------------------
    name = _clean_str(payload.get("requesterName"))
    if name:
        if not (MIN_NAME <= len(name) <= MAX_NAME):
            errs.append(ValidationError(
                "requesterName", "length",
                f"requesterName must be {MIN_NAME}-{MAX_NAME} characters."))
        else:
            result.normalized["requesterName"] = name
    elif payload.get("requesterName") not in (None, "") and not isinstance(payload.get("requesterName"), str):
        errs.append(ValidationError("requesterName", "type", "requesterName must be text."))

    # --- department -------------------------------------------------------
    dept_raw = _clean_str(payload.get("department"))
    if dept_raw:
        dept = _match_allowed(dept_raw, ALLOWED_DEPARTMENTS)
        if dept is None:
            errs.append(ValidationError(
                "department", "not_allowed",
                "Unknown department. Allowed: " + ", ".join(sorted(ALLOWED_DEPARTMENTS)) + "."))
        else:
            result.normalized["department"] = dept

    # --- equipmentType ----------------------------------------------------
    equip: str | None = None
    equip_raw = _clean_str(payload.get("equipmentType"))
    if equip_raw:
        equip = _match_allowed(equip_raw, set(EQUIPMENT_RULES))
        if equip is None:
            errs.append(ValidationError(
                "equipmentType", "not_allowed",
                "Unknown equipment type. Allowed: " + ", ".join(sorted(EQUIPMENT_RULES)) + "."))
        else:
            result.normalized["equipmentType"] = equip

    # --- quantity ---------------------------------------------------------
    if payload.get("quantity") is not None and payload.get("quantity") != "":
        qty = _coerce_quantity(payload["quantity"])
        if qty is None:
            errs.append(ValidationError("quantity", "type", "quantity must be a whole number."))
        elif qty < 1:
            errs.append(ValidationError("quantity", "min", "quantity must be at least 1."))
        elif equip is not None:
            max_qty, approval_above = EQUIPMENT_RULES[equip]
            if qty > max_qty:
                errs.append(ValidationError(
                    "quantity", "max",
                    f"quantity for {equip} cannot exceed {max_qty} per request."))
            else:
                result.normalized["quantity"] = qty
                if qty > approval_above:
                    result.approval_required = True
                    result.approval_reason = (
                        f"Requests for more than {approval_above} x {equip} need administrator approval.")
        else:
            # equipment type invalid/missing; keep the number but we can't apply limits
            result.normalized["quantity"] = qty

    # --- justification ----------------------------------------------------
    just = _clean_str(payload.get("justification"))
    if just:
        if len(just) < MIN_JUSTIFICATION:
            errs.append(ValidationError(
                "justification", "length",
                f"justification must be at least {MIN_JUSTIFICATION} characters."))
        elif len(just) > MAX_JUSTIFICATION:
            errs.append(ValidationError(
                "justification", "length",
                f"justification must be at most {MAX_JUSTIFICATION} characters."))
        elif any(p.search(just) for p in _SENSITIVE_PATTERNS):
            errs.append(ValidationError(
                "justification", "sensitive_data",
                "justification appears to contain personal or patient identifiers. "
                "Remove them and describe the business need only."))
        else:
            result.normalized["justification"] = just

    return result
