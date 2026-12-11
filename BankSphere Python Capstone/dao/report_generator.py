from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, List
from dao.transaction_service import TransactionService
from dao.fraud_detection_service import FraudDetectionService
from util.db_connection import DBConnection


class ReportGenerator:
    """Generates analytical and operational reports across accounts, transactions, and fraud flags."""

    def __init__(self, connection=None):
        self._connection = connection if connection is not None else DBConnection.get_connection()
        self._tx_service = TransactionService(self._connection)
        self._fraud_service = FraudDetectionService(self._connection)

    def generate_account_statement(
        self, account_id: int, from_date: datetime, to_date: datetime
    ) -> Dict[str, Any]:
        transactions = self._tx_service.get_statement(account_id, from_date, to_date)
        total_in = sum(
            (t.amount for t in transactions if t.transaction_type == "Deposit" or t.related_account_id == account_id),
            Decimal("0.00"),
        )
        total_out = sum(
            (
                t.amount
                for t in transactions
                if t.transaction_type == "Withdrawal"
                or (t.transaction_type == "Transfer" and t.account_id == account_id)
            ),
            Decimal("0.00"),
        )
        return {
            "account_id": account_id,
            "from_date": from_date,
            "to_date": to_date,
            "transaction_count": len(transactions),
            "total_inflow": total_in,
            "total_outflow": total_out,
            "transactions": transactions,
        }

    def generate_monthly_volume(self) -> List[Dict[str, Any]]:
        cursor = self._connection.cursor()
        try:
            query = (
                "SELECT DATE_FORMAT(TransactionDate, '%Y-%m') AS Month, "
                "TransactionType, COUNT(*) AS TxCount, SUM(Amount) AS TotalVolume "
                "FROM `Transaction` "
                "GROUP BY DATE_FORMAT(TransactionDate, '%Y-%m'), TransactionType "
                "ORDER BY Month DESC, TransactionType ASC"
            )
            cursor.execute(query)
            rows = cursor.fetchall()
            return [
                {
                    "month": r[0],
                    "transaction_type": r[1],
                    "transaction_count": r[2],
                    "total_volume": Decimal(str(r[3])),
                }
                for r in rows
            ]
        finally:
            cursor.close()

    def generate_top_spenders(self, limit: int = 5) -> List[Dict[str, Any]]:
        cursor = self._connection.cursor()
        try:
            query = (
                "SELECT c.CustomerID, c.FirstName, c.LastName, SUM(t.Amount) AS TotalSpent "
                "FROM Customer c "
                "JOIN Account a ON c.CustomerID = a.CustomerID "
                "JOIN `Transaction` t ON a.AccountID = t.AccountID "
                "WHERE t.TransactionType IN ('Withdrawal', 'Transfer') "
                "GROUP BY c.CustomerID, c.FirstName, c.LastName "
                "ORDER BY TotalSpent DESC "
                "LIMIT %s"
            )
            cursor.execute(query, (limit,))
            rows = cursor.fetchall()
            return [
                {
                    "customer_id": r[0],
                    "customer_name": f"{r[1]} {r[2]}",
                    "total_spent": Decimal(str(r[3])),
                }
                for r in rows
            ]
        finally:
            cursor.close()

    def generate_unreviewed_fraud_report(self):
        return self._fraud_service.get_unreviewed_flags()
