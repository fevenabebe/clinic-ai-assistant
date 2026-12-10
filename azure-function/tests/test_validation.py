import pytest
from validation import validate_equipment_request, EQUIPMENT_RULES


def good(**over):
    base = {
        "requesterName": "Alex Morgan",
        "department": "Outpatient",
        "equipmentType": "Laptop",
        "quantity": 2,
        "justification": "Replacing two end-of-life laptops at reception.",
    }
    base.update(over)
    return base


def codes(result):
    return {(e.field, e.code) for e in result.errors}


def test_valid_request_passes_and_is_normalized():
    r = validate_equipment_request(good(department="outpatient", equipmentType="laptop"))
    assert r.is_valid
    assert r.normalized["department"] == "Outpatient"
    assert r.normalized["equipmentType"] == "Laptop"
    assert r.normalized["quantity"] == 2
    assert r.approval_required is False


@pytest.mark.parametrize("field", ["requesterName", "department", "equipmentType",
                                   "quantity", "justification"])
def test_missing_required_field(field):
    p = good()
    del p[field]
    assert (field, "required") in codes(validate_equipment_request(p))


@pytest.mark.parametrize("field", ["requesterName", "department", "equipmentType", "justification"])
def test_blank_string_counts_as_missing(field):
    assert (field, "required") in codes(validate_equipment_request(good(**{field: "   "})))


def test_quantity_accepts_numeric_string():
    r = validate_equipment_request(good(quantity="3"))
    assert r.is_valid and r.normalized["quantity"] == 3


@pytest.mark.parametrize("bad", ["three", "2.5", True, [], {}, 2.5])
def test_quantity_wrong_type(bad):
    assert ("quantity", "type") in codes(validate_equipment_request(good(quantity=bad)))


@pytest.mark.parametrize("bad", [0, -1, "-4"])
def test_quantity_below_minimum(bad):
    assert ("quantity", "min") in codes(validate_equipment_request(good(quantity=bad)))


def test_quantity_above_type_maximum_rejected():
    max_qty = EQUIPMENT_RULES["Laptop"][0]
    r = validate_equipment_request(good(quantity=max_qty + 1))
    assert ("quantity", "max") in codes(r)


def test_quantity_at_maximum_allowed_but_needs_approval():
    max_qty = EQUIPMENT_RULES["Laptop"][0]
    r = validate_equipment_request(good(quantity=max_qty))
    assert r.is_valid and r.approval_required and r.approval_reason


def test_approval_threshold_boundary():
    above = EQUIPMENT_RULES["Laptop"][1]
    assert not validate_equipment_request(good(quantity=above)).approval_required
    assert validate_equipment_request(good(quantity=above + 1)).approval_required


def test_unknown_department_and_equipment():
    c = codes(validate_equipment_request(good(department="Cafeteria", equipmentType="Jetpack")))
    assert ("department", "not_allowed") in c
    assert ("equipmentType", "not_allowed") in c


def test_justification_too_short_and_too_long():
    assert ("justification", "length") in codes(validate_equipment_request(good(justification="need")))
    assert ("justification", "length") in codes(validate_equipment_request(good(justification="x" * 501)))


@pytest.mark.parametrize("text", [
    "Needed for patient John Smith's records workstation.",
    "Linked to MRN 123456 for the intake desk.",
    "Replacing the device used with 123-45-6789 data.",
])
def test_justification_with_identifiers_rejected(text):
    assert ("justification", "sensitive_data") in codes(validate_equipment_request(good(justification=text)))


def test_whitespace_and_control_chars_are_cleaned():
    r = validate_equipment_request(good(requesterName="  Alex\x00   Morgan \n"))
    assert r.normalized["requesterName"] == "Alex Morgan"


def test_name_wrong_type():
    assert ("requesterName", "type") in codes(validate_equipment_request(good(requesterName=123)))


def test_multiple_errors_reported_together():
    r = validate_equipment_request({})
    assert len(r.errors) == 5
