import unittest
from datetime import date, datetime, timedelta
from decimal import Decimal
from entity.customer import Customer
from entity.account import SavingsAccount, CheckingAccount
from entity.transaction import Transaction, TransferTransaction
from entity.card import Card
from entity.fraud_flag import FraudFlag
from exception.exceptions import (
    InsufficientBalanceError,
    InvalidTransactionAmountError,
    AccountFrozenError,
    DuplicateCustomerError,
    CardExpiredError,
)


class TestBankSphereEntities(unittest.TestCase):
    def setUp(self):
        Customer.reset_registry()

    def test_customer_unique_national_id_and_open_account(self):
        c1 = Customer(1, "Aarav", "Sharma", "a@test.com", "NID001", enforce_unique_registry=True)
        sav = SavingsAccount(10, 1, Decimal("500.00"))
        c1.open_account(sav)
        self.assertEqual(len(c1.accounts), 1)
        self.assertEqual(sav.customer_id, 1)

        with self.assertRaises(DuplicateCustomerError):
            Customer(2, "Priya", "Patel", "p@test.com", "NID001", enforce_unique_registry=True)

    def test_savings_account_rules(self):
        sav = SavingsAccount(10, 1, Decimal("1200.00"), interest_rate=Decimal("0.12"))
        interest = sav.apply_monthly_interest()
        self.assertEqual(interest, Decimal("12.00"))
        self.assertEqual(sav.balance, Decimal("1212.00"))

        with self.assertRaises(InsufficientBalanceError):
            sav.withdraw(Decimal("5000.00"))

        with self.assertRaises(ValueError):
            sav.interest_rate = Decimal("1.5")

    def test_checking_account_overdraft(self):
        chk = CheckingAccount(20, 1, Decimal("300.00"), overdraft_limit=Decimal("500.00"))
        chk.withdraw(Decimal("600.00"))
        self.assertEqual(chk.balance, Decimal("0.00"))
        self.assertEqual(chk.overdraft_limit, Decimal("200.00"))

        with self.assertRaises(InsufficientBalanceError):
            chk.withdraw(Decimal("250.00"))

    def test_frozen_account_blocks_transactions(self):
        sav = SavingsAccount(10, 1, Decimal("1000.00"), status="Frozen")
        with self.assertRaises(AccountFrozenError):
            sav.deposit(Decimal("100.00"))
        with self.assertRaises(AccountFrozenError):
            sav.withdraw(Decimal("50.00"))

    def test_transaction_and_transfer_rules(self):
        with self.assertRaises(InvalidTransactionAmountError):
            Transaction(1, 10, "Deposit", Decimal("-100.00"))

        s1 = SavingsAccount(10, 1, Decimal("1000.00"))
        s2 = SavingsAccount(11, 2, Decimal("500.00"))
        tx = TransferTransaction(1, 10, Decimal("250.00"), related_account_id=11, source_account=s1, related_account=s2)
        tx.execute()
        self.assertEqual(s1.balance, Decimal("750.00"))
        self.assertEqual(s2.balance, Decimal("750.00"))

        tx.reverse()
        self.assertEqual(s1.balance, Decimal("1000.00"))
        self.assertEqual(s2.balance, Decimal("500.00"))

        with self.assertRaises(ValueError):
            bad_tx = TransferTransaction(2, 10, Decimal("50.00"), related_account_id=10, source_account=s1, related_account=s1)
            bad_tx.execute()

    def test_card_and_fraud_flag_rules(self):
        expired_card = Card(1, 10, "**** **** **** 1111", date.today() - timedelta(days=10), "Active")
        self.assertTrue(expired_card.is_expired())
        with self.assertRaises(CardExpiredError):
            expired_card.authorize_transaction(25.0)

        active_card = Card(2, 10, "**** **** **** 2222", date.today() + timedelta(days=365), "Active")
        self.assertTrue(active_card.authorize_transaction(100.0))
        active_card.block()
        with self.assertRaises(CardExpiredError):
            active_card.authorize_transaction(100.0)

        flag = FraudFlag(1, 100, "Suspicious pattern", datetime.now(), False)
        flag.mark_reviewed()
        self.assertTrue(flag.reviewed)
        with self.assertRaises(ValueError):
            flag.mark_reviewed()


if __name__ == "__main__":
    unittest.main()
