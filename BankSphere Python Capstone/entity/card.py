from datetime import date
from typing import Optional
from exception.exceptions import CardExpiredError


class Card:
    def __init__(
        self,
        card_id: Optional[int] = None,
        account_id: Optional[int] = None,
        card_number_masked: str = "",
        expiry_date: Optional[date] = None,
        status: str = "Active",
    ):
        self._card_id = card_id
        self._account_id = account_id
        self._card_number_masked = card_number_masked
        self._expiry_date = expiry_date or date.today()
        self._status = status

    @property
    def card_id(self) -> Optional[int]:
        return self._card_id

    @card_id.setter
    def card_id(self, value: Optional[int]):
        self._card_id = value

    @property
    def account_id(self) -> Optional[int]:
        return self._account_id

    @account_id.setter
    def account_id(self, value: Optional[int]):
        self._account_id = value

    @property
    def card_number_masked(self) -> str:
        return self._card_number_masked

    @card_number_masked.setter
    def card_number_masked(self, value: str):
        self._card_number_masked = value

    @property
    def expiry_date(self) -> date:
        return self._expiry_date

    @expiry_date.setter
    def expiry_date(self, value: date):
        self._expiry_date = value

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str):
        self._status = value

    def block(self) -> None:
        self._status = "Blocked"

    def is_expired(self, reference_date: Optional[date] = None) -> bool:
        check_date = reference_date or date.today()
        if self._status == "Expired" or self._expiry_date < check_date:
            self._status = "Expired"
            return True
        return False

    def authorize_transaction(self, amount: float = 0.0) -> bool:
        if self._status == "Blocked":
            raise CardExpiredError(f"Card {self._card_number_masked} is Blocked and cannot authorize transactions.")
        if self.is_expired():
            raise CardExpiredError(f"Card {self._card_number_masked} is Expired and cannot authorize transactions.")
        return True

    def __repr__(self) -> str:
        return (
            f"Card(card_id={self._card_id}, account_id={self._account_id}, "
            f"card_number='{self._card_number_masked}', expiry='{self._expiry_date}', status='{self._status}')"
        )
