from typing import Any, Tuple

from consts import INVALID_REQUEST, OK, SALT
from request_type.types import ClientsInterestsRequest, MethodRequest, OnlineScoreRequest
from scoring import get_interests, get_score


def online_score_handler(
    request: MethodRequest, ctx: dict[str, Any]
) -> Tuple[dict, int]:
    r = OnlineScoreRequest(request.arguments)

    if not r.valid:
        return r.error, INVALID_REQUEST

    fields = set(r.not_nullable)

    has_phone_email = {"phone", "email"} <= fields
    has_name = {"first_name", "last_name"} <= fields
    has_gender_bday = {"gender", "birthday"} <= fields

    if not (has_phone_email or has_name or has_gender_bday):
        err = "There is at least one missing pair of"
        err += "phone-email, first name-last name, gender-birthday"
        return err, INVALID_REQUEST

    score = 42

    if not request.is_admin:
        score = get_score(
            r.phone,
            r.email,
            r.birthday,
            r.gender,
            r.first_name,
            r.last_name,
        )

    ctx["has"] = r.not_nullable
    return {"score": score}, OK


def clients_interests_handler(
    request: MethodRequest, ctx: dict[str, Any]
) -> Tuple[dict, int]:
    r = ClientsInterestsRequest(request.arguments)

    if not r.valid:
        return r.error, INVALID_REQUEST

    response = {}

    for i in r.client_ids:
        response[str(i)] = get_interests(SALT)

    ctx["nclients"] = len(r.client_ids)
    return response, OK


HANDLERS = {
    "online_score": online_score_handler,
    "clients_interests": clients_interests_handler,
}
