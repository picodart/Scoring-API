from consts import ADMIN_LOGIN
from request_type.fields import (
    ArgumentsField,
    BaseField,
    BirthDayField,
    CharField,
    ClientIDsField,
    DateField,
    EmailField,
    GenderField,
    PhoneField,
)


class BaseRequest:

    def __init__(self, request: dict):
        self.valid: bool = True
        self.not_nullable: list[str] = []
        self.errors: list[str] = []
        self.validate_request(request)

    def __str__(self) -> str:
        s = f"<{self.__class__.__name__}>\n"
        s += f"validate: {self.valid}\n"

        if not self.valid:
            return s

        for name, field in self.__class__.__dict__.items():
            if not isinstance(field, BaseField):
                continue

            s += f"{name}: {field.value}\n"

        return s

    def err(self, name: str, error: str) -> None:
        self.valid = False
        self.errors.append(f"{name}: {error}")

    @property
    def error(self):
        return ", ".join(self.errors)

    def validate_request(self, request: dict) -> None:
        for name, field in self.__class__.__dict__.items():
            if not isinstance(field, BaseField):
                continue

            r_val = request.get(name, None)

            if r_val is None:
                if field.required:
                    self.err(name, "The field is required")

                continue

            if field.validate(r_val):
                if not field.is_null(field.value):
                    self.not_nullable.append(name)

                setattr(self, name, field.value)
                continue

            self.err(name, field.error)


class ClientsInterestsRequest(BaseRequest):
    client_ids = ClientIDsField(required=True)
    date = DateField(required=False, nullable=True)


class OnlineScoreRequest(BaseRequest):
    first_name = CharField(required=False, nullable=True)
    last_name = CharField(required=False, nullable=True)
    email = EmailField(required=False, nullable=True)
    phone = PhoneField(required=False, nullable=True)
    birthday = BirthDayField(required=False, nullable=True)
    gender = GenderField(required=False, nullable=True)


class MethodRequest(BaseRequest):
    account = CharField(required=False, nullable=True)
    login = CharField(required=True, nullable=True)
    token = CharField(required=True, nullable=True)
    arguments = ArgumentsField(required=True, nullable=True)
    method = CharField(required=True, nullable=False)

    @property
    def is_admin(self) -> bool:
        return self.login == ADMIN_LOGIN
