"""Azure Function (Python v2 programming model): equipment request validation.

Endpoints
---------
POST /api/validate-equipment-request   (auth: function key)
GET  /api/health                       (auth: anonymous, no sensitive data)

Security notes
--------------
* The validate endpoint requires a function key (AuthLevel.FUNCTION). The key is
  passed by the custom connector / flow via the `x-functions-key` header and is
  stored in the connector connection, never in code.
  For production, prefer Microsoft Entra ID authentication (App Service
  Authentication / "Easy Auth") - see docs/deployment-guide.md.
* Logs contain a correlation id, error codes and non-identifying business fields
  only. Requester names and free-text justifications are never logged.
"""
from __future__ import annotations

import json
import logging
import uuid

import azure.functions as func

from validation import validate_equipment_request

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)
logger = logging.getLogger("clinic.equipment")

MAX_BODY_BYTES = 8 * 1024  # reject oversized bodies early


def _json(body: dict, status: int, correlation_id: str) -> func.HttpResponse:
    return func.HttpResponse(
        json.dumps(body),
        status_code=status,
        mimetype="application/json",
        headers={"x-correlation-id": correlation_id, "Cache-Control": "no-store"},
    )


def _error(status: int, code: str, message: str, cid: str) -> func.HttpResponse:
    return _json(
        {"status": "error", "correlationId": cid,
         "error": {"code": code, "message": message}},
        status, cid)


@app.route(route="validate-equipment-request", methods=["POST"])
def validate_equipment_request_http(req: func.HttpRequest) -> func.HttpResponse:
    # Honour a caller-supplied correlation id (from Power Automate) so one
    # request can be traced across flow run history and function logs.
    cid = req.headers.get("x-correlation-id") or str(uuid.uuid4())

    try:
        raw = req.get_body()
        if len(raw) > MAX_BODY_BYTES:
            return _error(413, "payload_too_large", "Request body is too large.", cid)

        try:
            payload = json.loads(raw.decode("utf-8")) if raw else None
        except (UnicodeDecodeError, json.JSONDecodeError):
            logger.warning("cid=%s invalid_json", cid)
            return _error(400, "invalid_json", "Request body must be valid JSON.", cid)

        if not isinstance(payload, dict):
            logger.warning("cid=%s body_not_object", cid)
            return _error(400, "invalid_body", "Request body must be a JSON object.", cid)

        result = validate_equipment_request(payload)

        if not result.is_valid:
            # Log field + code only; never log values.
            logger.info("cid=%s validation_failed errors=%s", cid,
                        [f"{e.field}:{e.code}" for e in result.errors])
            return _json({
                "status": "invalid",
                "correlationId": cid,
                "errors": [e.to_dict() for e in result.errors],
            }, 422, cid)

        n = result.normalized
        logger.info("cid=%s validation_ok dept=%s type=%s qty=%s approval=%s", cid,
                    n["department"], n["equipmentType"], n["quantity"],
                    result.approval_required)
        return _json({
            "status": "valid",
            "correlationId": cid,
            "normalized": n,
            "approval": {"required": result.approval_required,
                         "reason": result.approval_reason},
        }, 200, cid)

    except Exception:  # noqa: BLE001 - last-resort handler
        # logger.exception records the stack trace, which contains no request values.
        logger.exception("cid=%s unhandled_error", cid)
        return _error(500, "internal_error",
                      "Unexpected error. Quote the correlation id when reporting.", cid)


@app.route(route="health", methods=["GET"], auth_level=func.AuthLevel.ANONYMOUS)
def health(req: func.HttpRequest) -> func.HttpResponse:
    return func.HttpResponse(json.dumps({"status": "ok"}),
                             mimetype="application/json", status_code=200)
