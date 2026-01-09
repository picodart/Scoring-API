import re
from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from typing import Generic, TypeVar

from consts import Gender

T = TypeVar("T")


class BaseField(ABC, Generic[T]):

    def __init__(
        self,
        required: bool = False,
        nullable: bool = True,
    ):
        self.required = required
        self.nullable = nullable
        self.value: T | None = None
        self.error: str | None = None

    def is_null(self, val: T) -> bool:
        if isinstance(val, str) and val == "":
            return True

        if isinstance(val, dict) and val == {}:
            return True

        if isinstance(val, list) and val == []:
            return True

        return False

    def validate(self, val: T) -> bool:
        if not isinstance(val, self._expected_type):
            self.error = f"The field must be of the type {self._expected_type}"
            return False

        if not self.nullable:
            self.error = "The field not nullable"

            if self.is_null(val):
                return False

            self.error = None

        self.value = val
        return True

    @property
    @abstractmethod
    def _expected_type(self) -> type: ...


class CharField(BaseField[str]):
    @property
    def _expected_type(self) -> type:
        return str


class ArgumentsField(BaseField[dict]):
    @property
    def _expected_type(self) -> type:
        return dict


class EmailField(CharField):

    def validate(self, val: str) -> bool:
        if not super().validate(val):
            return False

        pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"

        if not bool(re.match(pattern, self.value)):
            self.value = None
            self.error = "Not valid email"
            return False

        return True


class PhoneField(BaseField[int]):
    @property
    def _expected_type(self) -> type:
        return str

    def validate(self, val: str | int) -> bool:
        val = str(val)

        if not super().validate(val):
            return False

        if len(val) != 11:
            self.error = "Phone number not valid"
            return False

        if val[0] != "7":
            self.error = "Phone number not valid"
            return False

        try:
            val = int(val)
        except ValueError:
            self.error = "Phone number must be int"
            return False

        return True


class DateField(BaseField[datetime]):
    @property
    def _expected_type(self) -> type:
        return str

    def validate(self, val: str) -> bool:
        if not super().validate(val):
            return False

        try:
            if len(val) != 10:
                raise ValueError()

            parsed_date = datetime.strptime(val, "%d.%m.%Y")
        except ValueError:
            self.error = "Date must be in the format 'DD.MM.YYYY'"
            return False

        self.value = parsed_date
        return True


class BirthDayField(DateField):
    def validate(self, val: str) -> bool:
        if not super().validate(val):
            return False

        if self.value:
            today = datetime.now()
            age = today - self.value
            max_age = timedelta(days=70 * 365)

            if age > max_age:
                self.error = "Age can be no more 70"
                self.value = None
                return False

        return True


class GenderField(BaseField[int]):
    @property
    def _expected_type(self) -> type:
        return int

    def validate(self, val: int) -> bool:
        if not super().validate(val):
            return False

        if val not in [g.value for g in Gender]:
            self.error = "Unknown type"
            return False

        return True


class ClientIDsField(BaseField[list[int]]):

    def __init__(self, required=False, nullable=False):
        super().__init__(required, nullable)

    @property
    def _expected_type(self) -> type:
        return list

    def validate(self, val: list) -> bool:
        if not super().validate(val):
            return False

        for item in val:
            if isinstance(item, int):
                continue

            self.error = "Must be list of int"
            self.value = None
            return False

        self.value = val
        return True
