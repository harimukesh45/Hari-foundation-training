import os
import tempfile
import unittest
from datetime import date, datetime, timedelta
from decimal import Decimal
from unittest.mock import MagicMock, patch
from util.property_util import PropertyUtil
from dao.customer_service import CustomerService
from dao.account_service import AccountService
from dao.transaction_service import TransactionService
from dao.card_service import CardService
from dao.fraud_detection_service import FraudDetectionService
from dao.report_generator import ReportGenerator
from entity.customer import Customer
from entity.account import SavingsAccount, CheckingAccount
from util.db_connection import DBConnection
from exception.exceptions import (
    AccountFrozenError, CardExpiredError, SuspiciousActivityError, DatabaseConnectionError,
    DuplicateCustomerError,
    AccountNotFoundError,
    InsufficientBalanceError,
    InvalidTransactionAmountError,
)


class TestServicesAndUtils(unittest.TestCase):
    def test_property_util_reads_connection_string(self):
        with tempfile.NamedTemporaryFile("w", delete=False) as tmp:
            tmp.write("host=127.0.0.1\nport=3306\ndatabase=BankSphereDB\nusername=admin\npassword=secret\n")
            tmp_path = tmp.name
        try:
            conn_str = PropertyUtil.get_property_string(tmp_path)
            self.assertIn("host=127.0.0.1", conn_str)
            self.assertIn("database=BankSphereDB", conn_str)
            self.assertIn("port=3306", conn_str)
        finally:
            os.remove(tmp_path)

    def test_customer_service_duplicate_check(self):
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_cursor.fetchone.return_value = (1, "Aarav", "Sharma", "a@test.com", "NID100001")

        service = CustomerService(connection=mock_conn)
        with self.assertRaises(DuplicateCustomerError):
            service.register_customer(Customer(first_name="Aarav", last_name="Sharma", email="a@test.com", national_id="NID100001"))

    def test_account_not_found(self):
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_cursor.fetchone.return_value = None

        service = AccountService(connection=mock_conn)
        with self.assertRaises(AccountNotFoundError):
            service.get_account_by_id(9999)

    def test_transaction_service_deposit_and_withdraw_validation(self):
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_cursor.fetchone.return_value = (1, 1, "Savings", Decimal("1000.00"), date(2024, 1, 1), "Active")
        mock_cursor.lastrowid = 50
        mock_cursor.rowcount = 1

        tx_service = TransactionService(connection=mock_conn)
        with self.assertRaises(InvalidTransactionAmountError):
            tx_service.deposit(1, -50)

        with self.assertRaises(InsufficientBalanceError):
            tx_service.withdraw(1, 5000)

        tx = tx_service.deposit(1, 250)
        self.assertEqual(tx.amount, Decimal("250"))
        self.assertEqual(tx.transaction_id, 50)

    def test_fraud_detection_and_report_generator(self):
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_cursor.fetchone.return_value = (10, 1, "Transfer", Decimal("15000.00"), datetime(2025, 1, 10, 12, 0, 0))
        mock_cursor.fetchall.return_value = [(1, 10, "High-value transaction", datetime(2025, 1, 10, 12, 1, 0), False)]
        mock_cursor.lastrowid = 1

        fraud_service = FraudDetectionService(connection=mock_conn)
        flag = fraud_service.evaluate(10)
        self.assertIsNotNone(flag)
        self.assertIn("High-value transaction", flag.reason)

        mock_cursor.fetchall.return_value = [(1, "Aarav", "Sharma", Decimal("12000.00"))]
        reports = ReportGenerator(connection=mock_conn)
        spenders = reports.generate_top_spenders(limit=1)
        self.assertEqual(spenders[0]["customer_name"], "Aarav Sharma")


    def setUp(self):
        Customer.reset_registry()
        self.conn = MagicMock()
        self.cursor = self.conn.cursor.return_value
        self.cursor.rowcount = 1
        self.cursor.lastrowid = 50
        self.row = (1, 1, 'Savings', Decimal('1000'), date(2024, 1, 1), 'Active')
        self.now = datetime(2025, 1, 10, 12)

    def test_missing_properties_file(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(DatabaseConnectionError, 'file not found'):
                PropertyUtil.get_property_string(os.path.join(folder, 'missing.properties'))

    def test_incomplete_properties_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'db.properties')
            with open(path, 'w') as f:
                f.write('host=localhost\n')
            with self.assertRaisesRegex(DatabaseConnectionError, 'Missing required DB properties'):
                PropertyUtil.get_property_string(path)

    def test_database_connection_failure(self):
        with patch.object(DBConnection, 'connection', None), \
             patch('util.db_connection.PropertyUtil.get_property_string', return_value='host=localhost;port=3306;database=BankSphereDB;user=test;password=test'), \
             patch('util.db_connection.mysql') as driver:
            driver.connector.connect.side_effect = OSError('Connection refused')
            with self.assertRaisesRegex(DatabaseConnectionError, 'Failed to connect'):
                DBConnection.get_connection()

    def test_get_customer_by_id(self):
        self.cursor.fetchone.return_value = (1, 'Aarav', 'Sharma', 'a@test.com', 'NID1')
        customer = CustomerService(self.conn).get_customer_by_id(1)
        self.assertEqual(customer.customer_id, 1)
        self.assertEqual(customer.first_name, 'Aarav')

    def test_customer_not_found(self):
        self.cursor.fetchone.return_value = None
        self.assertIsNone(CustomerService(self.conn).get_customer_by_id(999))

    def test_register_customer_success(self):
        self.cursor.fetchone.return_value = None
        customer = Customer(first_name='Priya', national_id='NID2')
        result = CustomerService(self.conn).register_customer(customer)
        self.assertEqual(result.customer_id, 50)
        self.conn.commit.assert_called_once()

    def test_update_customer(self):
        customer = Customer(customer_id=1, first_name='Priya', national_id='NID2')
        self.assertTrue(CustomerService(self.conn).update_customer(customer))
        self.conn.commit.assert_called_once()

    def test_delete_customer(self):
        self.assertTrue(CustomerService(self.conn).delete_customer(1))
        self.assertEqual(self.cursor.execute.call_args.args[1], (1,))
        self.conn.commit.assert_called_once()

    def test_get_checking_account(self):
        self.cursor.fetchone.return_value = (1, 1, 'Checking', Decimal('1000'), date(2024, 1, 1), 'Active')
        self.assertIsInstance(AccountService(self.conn).get_account_by_id(1), CheckingAccount)

    def test_open_account(self):
        account = SavingsAccount(customer_id=1, balance=500)
        result = AccountService(self.conn).open_account(account)
        self.assertEqual(result.account_id, 50)
        self.conn.commit.assert_called_once()

    def test_close_account(self):
        self.cursor.fetchone.return_value = self.row
        self.assertTrue(AccountService(self.conn).close_account(1))
        self.assertEqual(self.cursor.execute.call_args.args[1], ('Closed', 1))

    def test_invalid_transaction_amount_boundaries(self):
        service = TransactionService(self.conn)
        for method, args in [(service.deposit, (1,)), (service.withdraw, (1,)), (service.transfer, (1, 2))]:
            for amount in (0, -1, Decimal('-0.01')):
                with self.subTest(method=method.__name__, amount=amount):
                    with self.assertRaisesRegex(InvalidTransactionAmountError, 'greater than zero'):
                        method(*args, amount)
        self.conn.commit.assert_not_called()

    def test_frozen_and_closed_accounts(self):
        for status in ('Frozen', 'Closed'):
            with self.subTest(status=status):
                self.cursor.fetchone.return_value = self.row[:-1] + (status,)
                with self.assertRaises(AccountFrozenError):
                    TransactionService(self.conn).deposit(1, 100)
        self.conn.commit.assert_not_called()

    def test_withdraw_success(self):
        self.cursor.fetchone.return_value = self.row
        tx = TransactionService(self.conn).withdraw(1, 250)
        self.assertEqual(tx.amount, Decimal('250'))
        self.assertEqual(tx.transaction_type, 'Withdrawal')
        self.assertIn(('Savings', Decimal('750'), 'Active', 1), [c.args[1] for c in self.cursor.execute.call_args_list if len(c.args)>1])

    def test_transfer_success(self):
        destination = (2, 2, 'Savings', Decimal('500'), date(2024, 1, 1), 'Active')
        self.cursor.fetchone.side_effect = [self.row, destination, self.row, destination]
        tx = TransactionService(self.conn).transfer(1, 2, 200)
        self.assertEqual(tx.related_account_id, 2)
        params = [c.args[1] for c in self.cursor.execute.call_args_list if len(c.args)>1]
        self.assertIn(('Savings', Decimal('800'), 'Active', 1), params)
        self.assertIn(('Savings', Decimal('700'), 'Active', 2), params)

    def test_same_account_transfer_rejected(self):
        with self.assertRaisesRegex(ValueError, 'must be different'):
            TransactionService(self.conn).transfer(1, 1, 100)
        self.conn.commit.assert_not_called()

    def test_issue_card(self):
        self.cursor.fetchone.return_value = self.row
        card = CardService(self.conn).issue_card(1)
        self.assertEqual(card.card_id, 50)
        self.assertRegex(card.card_number_masked, r'^\*{4} \*{4} \*{4} \d{4}$')
        self.assertEqual(card.status, 'Active')

    def test_block_card(self):
        self.assertTrue(CardService(self.conn).block_card(1))
        self.assertEqual(self.cursor.execute.call_args.args[1], ('Blocked', 1))

    def test_card_authorization_success(self):
        self.cursor.fetchone.side_effect = [(1, 1, '**** 1234', date.today()+timedelta(days=30), 'Active'), self.row]
        self.assertTrue(CardService(self.conn).authorize(1, 100))

    def test_expired_and_blocked_cards(self):
        for status, expiry in [('Active', date.today()-timedelta(days=1)), ('Blocked', date.today()+timedelta(days=30))]:
            with self.subTest(status=status):
                self.cursor.fetchone.return_value = (1, 1, '**** 1234', expiry, status)
                with self.assertRaises(CardExpiredError):
                    CardService(self.conn).authorize(1, 100)

    def test_fraud_velocity_rule(self):
        self.cursor.fetchone.side_effect = [(10, 1, 'Transfer', Decimal('100'), self.now), (5,)]
        flag = FraudDetectionService(self.conn).evaluate(10)
        self.assertIn('Velocity rule triggered', flag.reason)
        self.assertFalse(flag.reviewed)

    def test_fraud_exception_and_normal_transaction(self):
        service = FraudDetectionService(self.conn, raise_on_suspicious=True)
        self.cursor.fetchone.return_value = (10, 1, 'Deposit', Decimal('9999.99'), self.now)
        self.assertIsNone(service.evaluate(10))
        self.conn.commit.assert_not_called()
        self.cursor.fetchone.return_value = (11, 1, 'Deposit', Decimal('10000'), self.now)
        with self.assertRaisesRegex(SuspiciousActivityError, 'High-value transaction'):
            service.evaluate(11)
        self.conn.commit.assert_called_once()

    def test_review_fraud_flag(self):
        service = FraudDetectionService(self.conn)
        self.cursor.fetchone.return_value = (1, 10, 'Suspicious', self.now, False)
        self.assertTrue(service.review_flag(1))
        self.cursor.fetchone.return_value = (1, 10, 'Suspicious', self.now, True)
        with self.assertRaisesRegex(ValueError, 'already been reviewed'):
            service.review_flag(1)

    def test_empty_account_statement(self):
        self.cursor.fetchone.return_value = self.row
        self.cursor.fetchall.return_value = []
        report = ReportGenerator(self.conn).generate_account_statement(1, datetime(2025, 1, 1), self.now)
        self.assertEqual(report['transaction_count'], 0)
        self.assertEqual(report['total_inflow'], Decimal('0'))
        self.assertEqual(report['total_outflow'], Decimal('0'))

    def test_monthly_volume_report(self):
        reports = ReportGenerator(self.conn)
        self.cursor.fetchall.return_value = [('2025-01', 'Deposit', 2, Decimal('500'))]
        result = reports.generate_monthly_volume()
        self.assertEqual(result[0]['transaction_count'], 2)
        self.assertEqual(result[0]['total_volume'], Decimal('500'))
        self.cursor.fetchall.return_value = []
        self.assertEqual(reports.generate_monthly_volume(), [])


if __name__ == "__main__":
    unittest.main()
