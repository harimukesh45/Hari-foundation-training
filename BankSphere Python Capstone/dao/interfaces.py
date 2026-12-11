from abc import ABC, abstractmethod
from datetime import datetime
from decimal import Decimal
from typing import List, Optional, Union
from entity.customer import Customer
from entity.account import Account
from entity.transaction import Transaction
from entity.card import Card
from entity.fraud_flag import FraudFlag


class ICustomerService(ABC):
    @abstractmethod
    def get_customer_by_id(self, customer_id: int) -> Optional[Customer]:
        pass

    @abstractmethod
    def get_customer_by_national_id(self, national_id: str) -> Optional[Customer]:
        pass

    @abstractmethod
    def register_customer(self, customer_data: Customer) -> Customer:
        pass

    @abstractmethod
    def update_customer(self, customer_data: Customer) -> bool:
        pass

    @abstractmethod
    def delete_customer(self, customer_id: int) -> bool:
        pass


class IAccountService(ABC):
    @abstractmethod
    def get_account_by_id(self, account_id: int) -> Account:
        pass

    @abstractmethod
    def get_accounts_by_customer_id(self, customer_id: int) -> List[Account]:
        pass

    @abstractmethod
    def open_account(self, account_data: Account) -> Account:
        pass

    @abstractmethod
    def update_account(self, account_data: Account) -> bool:
        pass

    @abstractmethod
    def close_account(self, account_id: int) -> bool:
        pass


class ITransactionService(ABC):
    @abstractmethod
    def deposit(self, account_id: int, amount: Union[Decimal, float]) -> Transaction:
        pass

    @abstractmethod
    def withdraw(self, account_id: int, amount: Union[Decimal, float]) -> Transaction:
        pass

    @abstractmethod
    def transfer(self, from_account_id: int, to_account_id: int, amount: Union[Decimal, float]) -> Transaction:
        pass

    @abstractmethod
    def get_statement(self, account_id: int, from_date: datetime, to_date: datetime) -> List[Transaction]:
        pass


class ICardService(ABC):
    @abstractmethod
    def get_cards_by_account_id(self, account_id: int) -> List[Card]:
        pass

    @abstractmethod
    def issue_card(self, account_id: int) -> Card:
        pass

    @abstractmethod
    def block_card(self, card_id: int) -> bool:
        pass

    @abstractmethod
    def authorize(self, card_id: int, amount: Union[Decimal, float]) -> bool:
        pass


class IFraudDetectionService(ABC):
    @abstractmethod
    def evaluate(self, transaction_id: int) -> Optional[FraudFlag]:
        pass

    @abstractmethod
    def get_unreviewed_flags(self) -> List[FraudFlag]:
        pass

    @abstractmethod
    def review_flag(self, flag_id: int) -> bool:
        pass
