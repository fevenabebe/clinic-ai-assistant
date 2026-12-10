import json
import logging

import azure.functions as func

import function_app


def _unwrap(builder):
    """The @app.route decorator returns a FunctionBuilder; the plain Python
    handler is reachable via builder._function.get_user_function()."""
    return builder._function.get_user_function()


def make_req(body, headers=None, raw=None):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else b"")
    return func.HttpRequest(
        method="POST", url="/api/validate-equipment-request",
        headers=headers or {}, body=data)


def call(req):
    return _unwrap(function_app.validate_equipment_request_http)(req)


GOOD = {
    "requesterName": "Alex Morgan", "department": "Outpatient",
    "equipmentType": "Laptop", "quantity": 2,
    "justification": "Replacing two end-of-life laptops at reception.",
}


def test_200_on_valid_request():
    r = call(make_req(GOOD))
    body = json.loads(r.get_body())
    assert r.status_code == 200
    assert body["status"] == "valid"
    assert body["approval"]["required"] is False
    assert r.headers["x-correlation-id"] == body["correlationId"]


def test_correlation_id_is_echoed():
    r = call(make_req(GOOD, headers={"x-correlation-id": "abc-123"}))
    assert json.loads(r.get_body())["correlationId"] == "abc-123"


def test_422_on_validation_failure():
    r = call(make_req({**GOOD, "quantity": 99}))
    body = json.loads(r.get_body())
    assert r.status_code == 422
    assert body["status"] == "invalid"
    assert body["errors"][0]["field"] == "quantity"


def test_400_on_invalid_json():
    r = call(make_req(None, raw=b"{not json"))
    assert r.status_code == 400
    assert json.loads(r.get_body())["error"]["code"] == "invalid_json"


def test_400_on_empty_body():
    assert call(make_req(None)).status_code == 400


def test_400_when_body_is_not_an_object():
    r = call(make_req(None, raw=b"[1,2,3]"))
    assert r.status_code == 400
    assert json.loads(r.get_body())["error"]["code"] == "invalid_body"


def test_413_on_oversized_body():
    r = call(make_req({**GOOD, "justification": "x" * 20000}))
    assert r.status_code == 413


def test_500_is_generic_and_does_not_leak_details(monkeypatch):
    def boom(_):
        raise RuntimeError("secret internal detail")
    monkeypatch.setattr(function_app, "validate_equipment_request", boom)
    r = call(make_req(GOOD))
    assert r.status_code == 500
    assert "secret internal detail" not in r.get_body().decode()


def test_logs_do_not_contain_requester_name_or_justification(caplog):
    caplog.set_level(logging.DEBUG, logger="clinic.equipment")
    call(make_req(GOOD))
    call(make_req({**GOOD, "quantity": 99}))
    text = caplog.text
    assert "Alex Morgan" not in text
    assert "end-of-life" not in text
    assert "validation_ok" in text and "validation_failed" in text


def test_health_endpoint():
    r = _unwrap(function_app.health)(
        func.HttpRequest(method="GET", url="/api/health", body=b""))
    assert r.status_code == 200
