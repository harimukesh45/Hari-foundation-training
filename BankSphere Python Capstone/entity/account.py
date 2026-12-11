from abc import ABC, abstractmethod
from datetime import date
from decimal import Decimal
from typing import Optional, Union
from exception.exceptions import (
    InsufficientBalanceError,
    InvalidTransactionAmountError,
    AccountFrozenError,
)


class Account(ABC):
    def __init__(
        self,
        account_id: Optional[int] = None,
        customer_id: Optional[int] = None,
        account_type: str = "",
        balance: Union[Decimal, float, int] = Decimal("0.00"),
        opened_date: Optional[date] = None,
        status: str = "Active",
    ):
        self._account_id = account_id
        self._customer_id = customer_id
        self._account_type = account_type
        self._balance = Decimal("0.00")
        self.balance = balance
        self._opened_date = opened_date or date.today()
        self._status = status

    @property
    def account_id(self) -> Optional[int]:
        return self._account_id

    @account_id.setter
    def account_id(self, value: Optional[int]):
        self._account_id = value

    @property
    def customer_id(self) -> Optional[int]:
        return self._customer_id

    @customer_id.setter
    def customer_id(self, value: Optional[int]):
        self._customer_id = value

    @property
    def account_type(self) -> str:
        return self._account_type

    @account_type.setter
    def account_type(self, value: str):
        self._account_type = value

    @property
    def balance(self) -> Decimal:
        return self._balance

    @balance.setter
    def balance(self, value: Union[Decimal, float, int]):
        dec_val = Decimal(str(value))
        if dec_val < Decimal("0.00"):
            raise InsufficientBalanceError("Balance cannot be negative.")
        self._balance = dec_val

    @property
    def opened_date(self) -> date:
        return self._opened_date

    @opened_date.setter
    def opened_date(self, value: date):
        self._opened_date = value

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str):
        self._status = value

    def _check_active(self) -> None:
        if self._status in ("Frozen", "Closed"):
            raise AccountFrozenError(f"Account {self._account_id} is {self._status} and cannot perform transactions.")

    def deposit(self, amount: Union[Decimal, float, int]) -> Decimal:
        self._check_active()
        dec_amount = Decimal(str(amount))
        if dec_amount <= Decimal("0.00"):
            raise InvalidTransactionAmountError("Deposit amount must be strictly positive.")
        self._balance += dec_amount
        return self._balance

    @abstractmethod
    def withdraw(self, amount: Union[Decimal, float, int]) -> Decimal:
        pass

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}(account_id={self._account_id}, customer_id={self._customer_id}, "
            f"type='{self._account_type}', balance={self._balance:.2f}, status='{self._status}')"
        )


class SavingsAccount(Account):
    def __init__(
        self,
        account_id: Optional[int] = None,
        customer_id: Optional[int] = None,
        balance: Union[Decimal, float, int] = Decimal("0.00"),
        opened_date: Optional[date] = None,
        status: str = "Active",
        interest_rate: Union[Decimal, float] = Decimal("0.04"),
    ):
        super().__init__(
            account_id=account_id,
            customer_id=customer_id,
            account_type="Savings",
            balance=balance,
            opened_date=opened_date,
            status=status,
        )
        self._interest_rate = Decimal("0.00")
        self.interest_rate = interest_rate

    @property
    def interest_rate(self) -> Decimal:
        return self._interest_rate

    @interest_rate.setter
    def interest_rate(self, value: Union[Decimal, float]):
        rate = Decimal(str(value))
        if rate < Decimal("0") or rate > Decimal("1"):
            raise ValueError("InterestRate must be between 0 and 1.")
        self._interest_rate = rate

    def withdraw(self, amount: Union[Decimal, float, int]) -> Decimal:
        self._check_active()
        dec_amount = Decimal(str(amount))
        if dec_amount <= Decimal("0.00"):
            raise InvalidTransactionAmountError("Withdrawal amount must be strictly positive.")
        if dec_amount > self._balance:
            raise InsufficientBalanceError(
                f"Insufficient balance: available {self._balance:.2f}, requested {dec_amount:.2f}."
            )
        self._balance -= dec_amount
        return self._balance

    def apply_monthly_interest(self) -> Decimal:
        self._check_active()
        monthly_interest = (self._balance * self._interest_rate / Decimal("12")).quantize(Decimal("0.01"))
        self._balance += monthly_interest
        return monthly_interest


class CheckingAccount(Account):
    def __init__(
        self,
        account_id: Optional[int] = None,
        customer_id: Optional[int] = None,
        balance: Union[Decimal, float, int] = Decimal("0.00"),
        opened_date: Optional[date] = None,
        status: str = "Active",
        overdraft_limit: Union[Decimal, float, int] = Decimal("500.00"),
    ):
        super().__init__(
            account_id=account_id,
            customer_id=customer_id,
            account_type="Checking",
            balance=balance,
            opened_date=opened_date,
            status=status,
        )
        self._overdraft_limit = Decimal("0.00")
        self.overdraft_limit = overdraft_limit

    @property
    def overdraft_limit(self) -> Decimal:
        return self._overdraft_limit

    @overdraft_limit.setter
    def overdraft_limit(self, value: Union[Decimal, float, int]):
        limit = Decimal(str(value))
        if limit < Decimal("0.00"):
            raise ValueError("OverdraftLimit cannot be negative.")
        self._overdraft_limit = limit

    def withdraw(self, amount: Union[Decimal, float, int]) -> Decimal:
        self._check_active()
        dec_amount = Decimal(str(amount))
        if dec_amount <= Decimal("0.00"):
            raise InvalidTransactionAmountError("Withdrawal amount must be strictly positive.")
        available_funds = self._balance + self._overdraft_limit
        if dec_amount > available_funds:
            raise InsufficientBalanceError(
                f"Amount {dec_amount:.2f} exceeds balance plus overdraft limit ({available_funds:.2f})."
            )
        # Keep balance >= 0 per database check constraint while tracking overdraft usage
        if dec_amount <= self._balance:
            self._balance -= dec_amount
        else:
            overdraft_used = dec_amount - self._balance
            self._balance = Decimal("0.00")
            self._overdraft_limit -= overdraft_used
        return self._balance
