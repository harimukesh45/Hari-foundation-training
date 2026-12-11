import os
from typing import Dict
from exception.exceptions import DatabaseConnectionError


class PropertyUtil:
    DEFAULT_CONFIG_PATH = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "config", "db.properties")
    )

    @staticmethod
    def load_properties(file_path: str = None) -> Dict[str, str]:
        path = file_path or PropertyUtil.DEFAULT_CONFIG_PATH
        if not os.path.exists(path):
            raise DatabaseConnectionError(f"Database properties file not found at: {path}")

        props: Dict[str, str] = {}
        try:
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    stripped = line.strip()
                    if not stripped or stripped.startswith("#"):
                        continue
                    if "=" in stripped:
                        key, value = stripped.split("=", 1)
                        props[key.strip()] = value.strip()
        except OSError as exc:
            raise DatabaseConnectionError(f"Unable to read properties file: {exc}") from exc

        required_keys = {"host", "database", "username", "password", "port"}
        missing = required_keys - set(props.keys())
        if missing:
            raise DatabaseConnectionError(f"Missing required DB properties: {', '.join(sorted(missing))}")
        return props

    @staticmethod
    def get_property_string(file_path: str = None) -> str:
        props = PropertyUtil.load_properties(file_path)
        return (
            f"host={props['host']};port={props['port']};database={props['database']};"
            f"user={props['username']};password={props['password']}"
        )
