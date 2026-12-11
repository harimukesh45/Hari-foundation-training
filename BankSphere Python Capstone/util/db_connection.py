from typing import Dict, Optional
from exception.exceptions import DatabaseConnectionError
from util.property_util import PropertyUtil

try:
    import mysql.connector
except ImportError:
    mysql = None


class DBConnection:
    connection = None

    @staticmethod
    def _parse_connection_string(conn_str: str) -> Dict[str, str]:
        params: Dict[str, str] = {}
        for part in conn_str.split(";"):
            if "=" in part:
                k, v = part.split("=", 1)
                params[k.strip()] = v.strip()
        return params

    @staticmethod
    def get_connection(file_path: Optional[str] = None):
        if DBConnection.connection is not None:
            try:
                if hasattr(DBConnection.connection, "is_connected") and DBConnection.connection.is_connected():
                    return DBConnection.connection
                elif not hasattr(DBConnection.connection, "is_connected"):
                    return DBConnection.connection
            except Exception:
                DBConnection.connection = None

        conn_str = PropertyUtil.get_property_string(file_path)
        params = DBConnection._parse_connection_string(conn_str)

        if mysql is None:
            raise DatabaseConnectionError(
                "mysql-connector-python is not installed. Run 'pip install mysql-connector-python'."
            )

        try:
            DBConnection.connection = mysql.connector.connect(
                host=params["host"],
                port=int(params["port"]),
                database=params["database"],
                user=params["user"],
                password=params["password"],
            )
            return DBConnection.connection
        except Exception as exc:
            raise DatabaseConnectionError(f"Failed to connect to MySQL database: {exc}") from exc

    @staticmethod
    def close_connection() -> None:
        if DBConnection.connection is not None:
            try:
                DBConnection.connection.close()
            finally:
                DBConnection.connection = None
