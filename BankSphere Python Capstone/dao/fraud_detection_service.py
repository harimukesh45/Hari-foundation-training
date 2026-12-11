from datetime import datetime, timedelta
from decimal import Decimal
from typing import List, Optional
from dao.interfaces import IFraudDetectionService
from entity.fraud_flag import FraudFlag
from exception.exceptions import SuspiciousActivityError
from util.db_connection import DBConnection


class FraudDetectionService(IFraudDetectionService):
    connection = None
    HIGH_VALUE_THRESHOLD = Decimal("10000.00")
    VELOCITY_WINDOW_MINUTES = 1
    VELOCITY_MAX_TRANSFERS = 3

    def __init__(self, connection=None, raise_on_suspicious: bool = False):
        if connection is not None:
            FraudDetectionService.connection = connection
        elif FraudDetectionService.connection is None:
            FraudDetectionService.connection = DBConnection.get_connection()
        self._raise_on_suspicious = raise_on_suspicious

    def _map_row(self, row) -> FraudFlag:
        return FraudFlag(
            flag_id=row[0],
            transaction_id=row[1],
            reason=row[2],
            flagged_on=row[3],
            reviewed=bool(row[4]),
        )

    def evaluate(self, transaction_id: int) -> Optional[FraudFlag]:
        cursor = FraudDetectionService.connection.cursor()
        try:
            cursor.execute(
                "SELECT TransactionID, AccountID, TransactionType, Amount, TransactionDate "
                "FROM `Transaction` WHERE TransactionID = %s",
                (transaction_id,),
            )
            tx_row = cursor.fetchone()
            if not tx_row:
                return None

            _, account_id, tx_type, amount, tx_date = tx_row
            dec_amount = Decimal(str(amount))
            reasons: List[str] = []

            if dec_amount >= self.HIGH_VALUE_THRESHOLD:
                reasons.append(f"High-value transaction ({dec_amount:.2f} >= {self.HIGH_VALUE_THRESHOLD:.2f})")

            if str(tx_type).lower() == "transfer" and isinstance(tx_date, datetime):
                window_start = tx_date - timedelta(minutes=self.VELOCITY_WINDOW_MINUTES)
                cursor.execute(
                    "SELECT COUNT(*) FROM `Transaction` "
                    "WHERE AccountID = %s AND TransactionType = 'Transfer' "
                    "AND TransactionDate BETWEEN %s AND %s",
                    (account_id, window_start, tx_date),
                )
                count_row = cursor.fetchone()
                transfer_count = count_row[0] if count_row else 0
                if transfer_count >= self.VELOCITY_MAX_TRANSFERS:
                    reasons.append(
                        f"Velocity rule triggered: {transfer_count} transfers within {self.VELOCITY_WINDOW_MINUTES} minutes"
                    )

            if not reasons:
                return None

            combined_reason = "; ".join(reasons)
            now = datetime.now()
            cursor.execute(
                "INSERT INTO FraudFlag (TransactionID, Reason, FlaggedOn, Reviewed) VALUES (%s, %s, %s, %s)",
                (transaction_id, combined_reason, now, False),
            )
            FraudDetectionService.connection.commit()
            flag = FraudFlag(
                flag_id=cursor.lastrowid,
                transaction_id=transaction_id,
                reason=combined_reason,
                flagged_on=now,
                reviewed=False,
            )
            if self._raise_on_suspicious:
                raise SuspiciousActivityError(combined_reason)
            return flag
        except SuspiciousActivityError:
            raise
        except Exception:
            FraudDetectionService.connection.rollback()
            raise
        finally:
            cursor.close()

    def get_unreviewed_flags(self) -> List[FraudFlag]:
        cursor = FraudDetectionService.connection.cursor()
        try:
            query = (
                "SELECT FlagID, TransactionID, Reason, FlaggedOn, Reviewed "
                "FROM FraudFlag WHERE Reviewed = FALSE ORDER BY FlaggedOn DESC"
            )
            cursor.execute(query)
            return [self._map_row(r) for r in cursor.fetchall()]
        finally:
            cursor.close()

    def review_flag(self, flag_id: int) -> bool:
        cursor = FraudDetectionService.connection.cursor()
        try:
            cursor.execute(
                "SELECT FlagID, TransactionID, Reason, FlaggedOn, Reviewed FROM FraudFlag WHERE FlagID = %s",
                (flag_id,),
            )
            row = cursor.fetchone()
            if not row:
                return False
            flag = self._map_row(row)
            flag.mark_reviewed()

            cursor.execute("UPDATE FraudFlag SET Reviewed = TRUE WHERE FlagID = %s", (flag_id,))
            FraudDetectionService.connection.commit()
            return cursor.rowcount > 0
        except Exception:
            FraudDetectionService.connection.rollback()
            raise
        finally:
            cursor.close()
