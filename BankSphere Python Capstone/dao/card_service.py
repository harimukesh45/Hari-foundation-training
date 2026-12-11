import random
from datetime import date
from decimal import Decimal
from typing import List, Union
from dao.interfaces import ICardService
from dao.account_service import AccountService
from entity.card import Card
from exception.exceptions import CardExpiredError, InvalidTransactionAmountError, InsufficientBalanceError
from util.db_connection import DBConnection


class CardService(ICardService):
    connection = None

    def __init__(self, connection=None):
        if connection is not None:
            CardService.connection = connection
        elif CardService.connection is None:
            CardService.connection = DBConnection.get_connection()
        self._account_service = AccountService(CardService.connection)

    def _map_row(self, row) -> Card:
        return Card(
            card_id=row[0],
            account_id=row[1],
            card_number_masked=row[2],
            expiry_date=row[3],
            status=row[4],
        )

    def get_cards_by_account_id(self, account_id: int) -> List[Card]:
        self._account_service.get_account_by_id(account_id)
        cursor = CardService.connection.cursor()
        try:
            query = "SELECT CardID, AccountID, CardNumberMasked, ExpiryDate, Status FROM Card WHERE AccountID = %s"
            cursor.execute(query, (account_id,))
            return [self._map_row(r) for r in cursor.fetchall()]
        finally:
            cursor.close()

    def issue_card(self, account_id: int) -> Card:
        account = self._account_service.get_account_by_id(account_id)
        account._check_active()
        last_four = f"{random.randint(1000, 9999)}"
        masked = f"**** **** **** {last_four}"
        today = date.today()
        expiry = date(today.year + 4, today.month, 28)

        cursor = CardService.connection.cursor()
        try:
            query = (
                "INSERT INTO Card (AccountID, CardNumberMasked, ExpiryDate, Status) "
                "VALUES (%s, %s, %s, %s)"
            )
            cursor.execute(query, (account_id, masked, expiry, "Active"))
            CardService.connection.commit()
            return Card(
                card_id=cursor.lastrowid,
                account_id=account_id,
                card_number_masked=masked,
                expiry_date=expiry,
                status="Active",
            )
        except Exception:
            CardService.connection.rollback()
            raise
        finally:
            cursor.close()

    def block_card(self, card_id: int) -> bool:
        cursor = CardService.connection.cursor()
        try:
            query = "UPDATE Card SET Status = %s WHERE CardID = %s"
            cursor.execute(query, ("Blocked", card_id))
            CardService.connection.commit()
            return cursor.rowcount > 0
        except Exception:
            CardService.connection.rollback()
            raise
        finally:
            cursor.close()

    def authorize(self, card_id: int, amount: Union[Decimal, float]) -> bool:
        dec_amount = Decimal(str(amount))
        if dec_amount <= Decimal("0.00"):
            raise InvalidTransactionAmountError("Authorization amount must be strictly positive.")

        cursor = CardService.connection.cursor()
        try:
            query = "SELECT CardID, AccountID, CardNumberMasked, ExpiryDate, Status FROM Card WHERE CardID = %s"
            cursor.execute(query, (card_id,))
            row = cursor.fetchone()
            if not row:
                raise ValueError(f"Card with ID {card_id} not found.")
            card = self._map_row(row)
        finally:
            cursor.close()

        card.authorize_transaction(float(dec_amount))
        account = self._account_service.get_account_by_id(card.account_id)
        account._check_active()
        if dec_amount > account.balance:
            raise InsufficientBalanceError(
                f"Card authorization declined: amount {dec_amount:.2f} exceeds balance {account.balance:.2f}."
            )
        return True
