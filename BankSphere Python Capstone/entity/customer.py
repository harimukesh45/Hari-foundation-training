from typing import List, Optional
from exception.exceptions import DuplicateCustomerError


class Customer:
    _registered_national_ids = set()

    def __init__(
        self,
        customer_id: Optional[int] = None,
        first_name: str = "",
        last_name: str = "",
        email: str = "",
        national_id: str = "",
        accounts: Optional[List] = None,
        enforce_unique_registry: bool = False,
    ):
        self._customer_id = customer_id
        self._first_name = first_name
        self._last_name = last_name
        self._email = email
        self._national_id = ""
        if national_id:
            self.set_national_id(national_id, enforce_unique=enforce_unique_registry)
        self._accounts = list(accounts) if accounts is not None else []

    @classmethod
    def reset_registry(cls):
        cls._registered_national_ids.clear()

    def set_national_id(self, value: str, enforce_unique: bool = False):
        if enforce_unique and value in Customer._registered_national_ids and value != self._national_id:
            raise DuplicateCustomerError(f"Customer with NationalID '{value}' already exists.")
        if self._national_id in Customer._registered_national_ids:
            Customer._registered_national_ids.discard(self._national_id)
        self._national_id = value
        if value:
            Customer._registered_national_ids.add(value)

    @property
    def customer_id(self) -> Optional[int]:
        return self._customer_id

    @customer_id.setter
    def customer_id(self, value: Optional[int]):
        self._customer_id = value

    @property
    def first_name(self) -> str:
        return self._first_name

    @first_name.setter
    def first_name(self, value: str):
        self._first_name = value

    @property
    def last_name(self) -> str:
        return self._last_name

    @last_name.setter
    def last_name(self, value: str):
        self._last_name = value

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str):
        self._email = value

    @property
    def national_id(self) -> str:
        return self._national_id

    @national_id.setter
    def national_id(self, value: str):
        self.set_national_id(value, enforce_unique=True)

    @property
    def accounts(self) -> List:
        return self._accounts

    @accounts.setter
    def accounts(self, value: List):
        self._accounts = list(value)

    def open_account(self, account) -> None:
        if account is None:
            raise ValueError("Account cannot be None.")
        account.customer_id = self._customer_id
        self._accounts.append(account)

    def __repr__(self) -> str:
        return (
            f"Customer(customer_id={self._customer_id}, name='{self._first_name} {self._last_name}', "
            f"email='{self._email}', national_id='{self._national_id}', accounts={len(self._accounts)})"
        )
