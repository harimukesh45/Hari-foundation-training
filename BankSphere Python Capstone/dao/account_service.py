from datetime import date
from decimal import Decimal
from typing import List
from dao.interfaces import IAccountService
from entity.account import Account, SavingsAccount, CheckingAccount
from exception.exceptions import AccountNotFoundError
from util.db_connection import DBConnection


class AccountService(IAccountService):
    connection = None

    def __init__(self, connection=None):
        if connection is not None:
            AccountService.connection = connection
        elif AccountService.connection is None:
            AccountService.connection = DBConnection.get_connection()

    def _map_row(self, row) -> Account:
        account_id, customer_id, account_type, balance, opened_date, status = row
        if str(account_type).lower() == "checking":
            return CheckingAccount(
                account_id=account_id,
                customer_id=customer_id,
                balance=Decimal(str(balance)),
                opened_date=opened_date,
                status=status,
            )
        return SavingsAccount(
            account_id=account_id,
            customer_id=customer_id,
            balance=Decimal(str(balance)),
            opened_date=opened_date,
            status=status,
        )

    def get_account_by_id(self, account_id: int) -> Account:
        cursor = AccountService.connection.cursor()
        try:
            query = (
                "SELECT AccountID, CustomerID, AccountType, Balance, OpenedDate, Status "
                "FROM Account WHERE AccountID = %s"
            )
            cursor.execute(query, (account_id,))
            row = cursor.fetchone()
            if not row:
                raise AccountNotFoundError(f"Account with ID {account_id} was not found.")
            return self._map_row(row)
        finally:
            cursor.close()

    def get_accounts_by_customer_id(self, customer_id: int) -> List[Account]:
        cursor = AccountService.connection.cursor()
        try:
            query = (
                "SELECT AccountID, CustomerID, AccountType, Balance, OpenedDate, Status "
                "FROM Account WHERE CustomerID = %s"
            )
            cursor.execute(query, (customer_id,))
            rows = cursor.fetchall()
            return [self._map_row(r) for r in rows]
        finally:
            cursor.close()

    def open_account(self, account_data: Account) -> Account:
        cursor = AccountService.connection.cursor()
        try:
            opened = account_data.opened_date or date.today()
            status = account_data.status or "Active"
            query = (
                "INSERT INTO Account (CustomerID, AccountType, Balance, OpenedDate, Status) "
                "VALUES (%s, %s, %s, %s, %s)"
            )
            cursor.execute(
                query,
                (
                    account_data.customer_id,
                    account_data.account_type,
                    account_data.balance,
                    opened,
                    status,
                ),
            )
            AccountService.connection.commit()
            account_data.account_id = cursor.lastrowid
            account_data.opened_date = opened
            account_data.status = status
            return account_data
        except Exception:
            AccountService.connection.rollback()
            raise
        finally:
            cursor.close()

    def update_account(self, account_data: Account) -> bool:
        self.get_account_by_id(account_data.account_id)
        cursor = AccountService.connection.cursor()
        try:
            query = (
                "UPDATE Account SET AccountType = %s, Balance = %s, Status = %s "
                "WHERE AccountID = %s"
            )
            cursor.execute(
                query,
                (
                    account_data.account_type,
                    account_data.balance,
                    account_data.status,
                    account_data.account_id,
                ),
            )
            AccountService.connection.commit()
            return cursor.rowcount > 0
        except Exception:
            AccountService.connection.rollback()
            raise
        finally:
            cursor.close()

    def close_account(self, account_id: int) -> bool:
        self.get_account_by_id(account_id)
        cursor = AccountService.connection.cursor()
        try:
            query = "UPDATE Account SET Status = %s WHERE AccountID = %s"
            cursor.execute(query, ("Closed", account_id))
            AccountService.connection.commit()
            return cursor.rowcount > 0
        except Exception:
            AccountService.connection.rollback()
            raise
        finally:
            cursor.close()
