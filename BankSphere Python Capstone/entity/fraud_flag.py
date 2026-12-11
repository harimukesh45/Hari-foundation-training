from datetime import datetime
from typing import Optional


class FraudFlag:
    def __init__(
        self,
        flag_id: Optional[int] = None,
        transaction_id: Optional[int] = None,
        reason: str = "",
        flagged_on: Optional[datetime] = None,
        reviewed: bool = False,
    ):
        self._flag_id = flag_id
        self._transaction_id = transaction_id
        self._reason = reason
        self._flagged_on = flagged_on or datetime.now()
        self._reviewed = bool(reviewed)

    @property
    def flag_id(self) -> Optional[int]:
        return self._flag_id

    @flag_id.setter
    def flag_id(self, value: Optional[int]):
        self._flag_id = value

    @property
    def transaction_id(self) -> Optional[int]:
        return self._transaction_id

    @transaction_id.setter
    def transaction_id(self, value: Optional[int]):
        self._transaction_id = value

    @property
    def reason(self) -> str:
        return self._reason

    @reason.setter
    def reason(self, value: str):
        self._reason = value

    @property
    def flagged_on(self) -> datetime:
        return self._flagged_on

    @flagged_on.setter
    def flagged_on(self, value: datetime):
        self._flagged_on = value

    @property
    def reviewed(self) -> bool:
        return self._reviewed

    @reviewed.setter
    def reviewed(self, value: bool):
        self._reviewed = bool(value)

    def mark_reviewed(self) -> None:
        if self._reviewed:
            raise ValueError(f"FraudFlag {self._flag_id} has already been reviewed.")
        self._reviewed = True

    def __repr__(self) -> str:
        return (
            f"FraudFlag(flag_id={self._flag_id}, transaction_id={self._transaction_id}, "
            f"reason='{self._reason}', flagged_on='{self._flagged_on}', reviewed={self._reviewed})"
        )
