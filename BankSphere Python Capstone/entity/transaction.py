from datetime import datetime
from decimal import Decimal
from typing import Optional, Union
from exception.exceptions import InvalidTransactionAmountError


class Transaction:
    def __init__(
        self,
        transaction_id: Optional[int] = None,
        account_id: Optional[int] = None,
        transaction_type: str = "Deposit",
        amount: Union[Decimal, float, int] = Decimal("1.00"),
        transaction_date: Optional[datetime] = None,
        related_account_id: Optional[int] = None,
        account=None,
    ):
        self._transaction_id = transaction_id
        self._account_id = account_id
        self._transaction_type = transaction_type
        self._amount = Decimal("0.00")
        self.amount = amount
        self._transaction_date = transaction_date or datetime.now()
        self._related_account_id = related_account_id
        self._account = account
        self._executed = False
        self._reversed = False

    @property
    def transaction_id(self) -> Optional[int]:
        return self._transaction_id

    @transaction_id.setter
    def transaction_id(self, value: Optional[int]):
        self._transaction_id = value

    @property
    def account_id(self) -> Optional[int]:
        return self._account_id

    @account_id.setter
    def account_id(self, value: Optional[int]):
        self._account_id = value

    @property
    def transaction_type(self) -> str:
        return self._transaction_type

    @transaction_type.setter
    def transaction_type(self, value: str):
        self._transaction_type = value

    @property
    def amount(self) -> Decimal:
        return self._amount

    @amount.setter
    def amount(self, value: Union[Decimal, float, int]):
        dec_val = Decimal(str(value))
        if dec_val <= Decimal("0.00"):
            raise InvalidTransactionAmountError("Transaction amount must be strictly positive.")
        self._amount = dec_val

    @property
    def transaction_date(self) -> datetime:
        return self._transaction_date

    @transaction_date.setter
    def transaction_date(self, value: datetime):
        self._transaction_date = value

    @property
    def related_account_id(self) -> Optional[int]:
        return self._related_account_id

    @related_account_id.setter
    def related_account_id(self, value: Optional[int]):
        self._related_account_id = value

    @property
    def account(self):
        return self._account

    @account.setter
    def account(self, value):
        self._account = value

    def execute(self) -> bool:
        if self._amount <= Decimal("0.00"):
            raise InvalidTransactionAmountError("Transaction amount must be strictly positive.")
        if self._account is not None:
            tx_type = self._transaction_type.lower()
            if tx_type == "deposit":
                self._account.deposit(self._amount)
            elif tx_type == "withdrawal":
                self._account.withdraw(self._amount)
        self._executed = True
        return True

    def reverse(self) -> bool:
        if not self._executed:
            raise RuntimeError("Cannot reverse a transaction that has not been executed.")
        if self._reversed:
            raise RuntimeError("Transaction has already been reversed.")
        if self._account is not None:
            tx_type = self._transaction_type.lower()
            if tx_type == "deposit":
                self._account.withdraw(self._amount)
            elif tx_type == "withdrawal":
                self._account.deposit(self._amount)
        self._reversed = True
        return True

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}(transaction_id={self._transaction_id}, account_id={self._account_id}, "
            f"type='{self._transaction_type}', amount={self._amount:.2f}, date='{self._transaction_date}')"
        )


class TransferTransaction(Transaction):
    def __init__(
        self,
        transaction_id: Optional[int] = None,
        account_id: Optional[int] = None,
        amount: Union[Decimal, float, int] = Decimal("1.00"),
        transaction_date: Optional[datetime] = None,
        related_account_id: Optional[int] = None,
        source_account=None,
        related_account=None,
    ):
        super().__init__(
            transaction_id=transaction_id,
            account_id=account_id,
            transaction_type="Transfer",
            amount=amount,
            transaction_date=transaction_date,
            related_account_id=related_account_id,
            account=source_account,
        )
        self._related_account = related_account
        if self._related_account is not None and self._related_account_id is None:
            self._related_account_id = self._related_account.account_id

    @property
    def related_account(self):
        return self._related_account

    @related_account.setter
    def related_account(self, value):
        self._related_account = value
        if value is not None:
            self._related_account_id = value.account_id

    def execute(self) -> bool:
        if self._amount <= Decimal("0.00"):
            raise InvalidTransactionAmountError("Transfer amount must be strictly positive.")
        if (
            self._account_id is not None
            and self._related_account_id is not None
            and self._account_id == self._related_account_id
        ):
            raise ValueError("Source and destination accounts must be different.")
        if self._account is not None and self._related_account is not None:
            if self._account is self._related_account:
                raise ValueError("Source and destination accounts must be different.")
            self._account.withdraw(self._amount)
            self._related_account.deposit(self._amount)
        self._executed = True
        return True

    def reverse(self) -> bool:
        if not self._executed or self._reversed:
            raise RuntimeError("Transfer cannot be reversed.")
        if self._account is not None and self._related_account is not None:
            self._related_account.withdraw(self._amount)
            self._account.deposit(self._amount)
        self._reversed = True
        return True
