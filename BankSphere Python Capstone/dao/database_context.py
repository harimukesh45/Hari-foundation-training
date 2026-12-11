from typing import Any, List, Optional, Tuple
from util.db_connection import DBConnection
from exception.exceptions import DatabaseConnectionError


class DatabaseContext:
    """Handles database connections, parameterized queries, and transaction lifecycles."""

    def __init__(self, connection=None):
        self._connection = connection if connection is not None else DBConnection.get_connection()

    @property
    def connection(self):
        return self._connection

    def execute_query(self, query: str, params: Optional[Tuple[Any, ...]] = None) -> List[Tuple[Any, ...]]:
        cursor = None
        try:
            cursor = self._connection.cursor()
            cursor.execute(query, params or ())
            return cursor.fetchall()
        except Exception as exc:
            raise DatabaseConnectionError(f"Query execution failed: {exc}") from exc
        finally:
            if cursor is not None:
                cursor.close()

    def execute_non_query(self, query: str, params: Optional[Tuple[Any, ...]] = None) -> int:
        cursor = None
        try:
            cursor = self._connection.cursor()
            cursor.execute(query, params or ())
            self._connection.commit()
            return cursor.lastrowid if cursor.lastrowid else cursor.rowcount
        except Exception as exc:
            if hasattr(self._connection, "rollback"):
                self._connection.rollback()
            raise DatabaseConnectionError(f"Command execution failed: {exc}") from exc
        finally:
            if cursor is not None:
                cursor.close()

    def test_connection(self) -> bool:
        rows = self.execute_query("SELECT 1")
        return bool(rows and rows[0][0] == 1)

    def close(self) -> None:
        DBConnection.close_connection()
        self._connection = None
