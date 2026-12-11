from datetime import datetime
from decimal import Decimal
from typing import List, Union
from dao.interfaces import ITransactionService
from dao.account_service import AccountService
from entity.transaction import Transaction, TransferTransaction
from exception.exceptions import InvalidTransactionAmountError
from util.db_connection import DBConnection


class TransactionService(ITransactionService):
    connection = None

    def __init__(self, connection=None, fraud_service=None):
        if connection is not None:
            TransactionService.connection = connection
        elif TransactionService.connection is None:
            TransactionService.connection = DBConnection.get_connection()
        self._account_service = AccountService(TransactionService.connection)
        self._fraud_service = fraud_service

    def _record_transaction(
        self,
        account_id: int,
        tx_type: str,
        amount: Decimal,
        related_account_id: int = None,
    ) -> Transaction:
        cursor = TransactionService.connection.cursor()
        now = datetime.now()
        try:
            query = (
                "INSERT INTO `Transaction` (AccountID, TransactionType, Amount, TransactionDate, RelatedAccountID) "
                "VALUES (%s, %s, %s, %s, %s)"
            )
            cursor.execute(query, (account_id, tx_type, amount, now, related_account_id))
            TransactionService.connection.commit()
            tx_id = cursor.lastrowid
            if tx_type == "Transfer":
                tx = TransferTransaction(
                    transaction_id=tx_id,
                    account_id=account_id,
                    amount=amount,
                    transaction_date=now,
                    related_account_id=related_account_id,
                )
            else:
                tx = Transaction(
                    transaction_id=tx_id,
                    account_id=account_id,
                    transaction_type=tx_type,
                    amount=amount,
                    transaction_date=now,
                    related_account_id=related_account_id,
                )
            if self._fraud_service is not None and tx_id:
                self._fraud_service.evaluate(tx_id)
            return tx
        except Exception:
            TransactionService.connection.rollback()
            raise
        finally:
            cursor.close()

    def deposit(self, account_id: int, amount: Union[Decimal, float]) -> Transaction:
        dec_amount = Decimal(str(amount))
        if dec_amount <= Decimal("0.00"):
            raise InvalidTransactionAmountError("Deposit amount must be greater than zero.")

        account = self._account_service.get_account_by_id(account_id)
        account.deposit(dec_amount)
        self._account_service.update_account(account)
        return self._record_transaction(account_id, "Deposit", dec_amount, None)

    def withdraw(self, account_id: int, amount: Union[Decimal, float]) -> Transaction:
        dec_amount = Decimal(str(amount))
        if dec_amount <= Decimal("0.00"):
            raise InvalidTransactionAmountError("Withdrawal amount must be greater than zero.")

        account = self._account_service.get_account_by_id(account_id)
        account.withdraw(dec_amount)
        self._account_service.update_account(account)
        return self._record_transaction(account_id, "Withdrawal", dec_amount, None)

    def transfer(self, from_account_id: int, to_account_id: int, amount: Union[Decimal, float]) -> Transaction:
        dec_amount = Decimal(str(amount))
        if dec_amount <= Decimal("0.00"):
            raise InvalidTransactionAmountError("Transfer amount must be greater than zero.")
        if from_account_id == to_account_id:
            raise ValueError("Source and destination accounts must be different.")

        source = self._account_service.get_account_by_id(from_account_id)
        destination = self._account_service.get_account_by_id(to_account_id)

        transfer_tx = TransferTransaction(
            account_id=from_account_id,
            amount=dec_amount,
            related_account_id=to_account_id,
            source_account=source,
            related_account=destination,
        )
        transfer_tx.execute()

        self._account_service.update_account(source)
        self._account_service.update_account(destination)
        return self._record_transaction(from_account_id, "Transfer", dec_amount, to_account_id)

    def get_statement(self, account_id: int, from_date: datetime, to_date: datetime) -> List[Transaction]:
        self._account_service.get_account_by_id(account_id)
        cursor = TransactionService.connection.cursor()
        try:
            query = (
                "SELECT TransactionID, AccountID, TransactionType, Amount, TransactionDate, RelatedAccountID "
                "FROM `Transaction` "
                "WHERE (AccountID = %s OR RelatedAccountID = %s) "
                "AND TransactionDate BETWEEN %s AND %s "
                "ORDER BY TransactionDate ASC"
            )
            cursor.execute(query, (account_id, account_id, from_date, to_date))
            rows = cursor.fetchall()
            results: List[Transaction] = []
            for r in rows:
                tx_id, acc_id, tx_type, amt, tx_date, rel_id = r
                if str(tx_type).lower() == "transfer":
                    results.append(
                        TransferTransaction(
                            transaction_id=tx_id,
                            account_id=acc_id,
                            amount=Decimal(str(amt)),
                            transaction_date=tx_date,
                            related_account_id=rel_id,
                        )
                    )
                else:
                    results.append(
                        Transaction(
                            transaction_id=tx_id,
                            account_id=acc_id,
                            transaction_type=tx_type,
                            amount=Decimal(str(amt)),
                            transaction_date=tx_date,
                            related_account_id=rel_id,
                        )
                    )
            return results
        finally:
            cursor.close()
