import datetime
import hashlib
import json
import logging
import uuid
from http.server import BaseHTTPRequestHandler
from typing import Any, Callable, Dict

from consts import (
    ADMIN_SALT,
    BAD_REQUEST,
    ERRORS,
    FORBIDDEN,
    INTERNAL_ERROR,
    INVALID_REQUEST,
    NOT_FOUND,
    OK,
    SALT,
)
from request_type.types import MethodRequest
from server.handlers import HANDLERS


def check_auth(request: MethodRequest) -> bool:
    if request.is_admin:
        digest = hashlib.sha512(
            (datetime.datetime.now().strftime("%Y%m%d%H") + ADMIN_SALT).encode("utf-8")
        ).hexdigest()
    else:
        digest = hashlib.sha512(
            (request.account + request.login + SALT).encode("utf-8")
        ).hexdigest()

    auth_success = digest == request.token

    if auth_success:
        logging.info(f"auth success for {request.login}")
    else:
        logging.info(f"auth failed for {request.login}")

    return auth_success


def method_handler(
    request: dict[str, Any],
    ctx: dict[str, Any],
) -> tuple[dict[str, Any], int]:
    r_body = request.get("body", None)

    if not r_body:
        return {}, INVALID_REQUEST

    r = MethodRequest(r_body)

    if not r.valid:
        return r.error, INVALID_REQUEST

    if not check_auth(r):
        return {}, FORBIDDEN

    if not (handler := HANDLERS.get(r.method, None)):
        err = f"method '{r.method}' not found"
        logging.error(err)
        return err, INVALID_REQUEST

    return handler(r, ctx)


class MainHTTPHandler(BaseHTTPRequestHandler):
    router: dict[str, Callable] = {"method": method_handler}

    def get_request_id(self, headers: Dict[str, str]) -> str:
        return headers.get("HTTP_X_REQUEST_ID", uuid.uuid4().hex)

    def do_POST(self) -> None:
        response, code = {}, OK
        context = {"request_id": self.get_request_id(self.headers)}
        request = None

        try:
            data_string = self.rfile.read(int(self.headers["Content-Length"]))
            request = json.loads(data_string)
        except Exception:
            code = BAD_REQUEST

        if request:
            path = self.path.strip("/")
            logging.info("%s: %s %s" % (self.path, data_string, context["request_id"]))

            if path in self.router:
                try:
                    response, code = self.router[path](
                        {"body": request, "headers": self.headers},
                        context,
                    )
                except Exception as e:
                    logging.exception("Unexpected error: %s" % e)
                    code = INTERNAL_ERROR
            else:
                code = NOT_FOUND

        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()

        if code not in ERRORS:
            r = {"response": response, "code": code}
        else:
            r = {"error": response or ERRORS.get(code, "Unknown Error"), "code": code}

        context.update(r)
        logging.info(context)
        self.wfile.write(json.dumps(r).encode("utf-8"))
