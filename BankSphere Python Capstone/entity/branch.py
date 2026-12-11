from typing import Optional


class Branch:
    def __init__(
        self,
        branch_id: Optional[int] = None,
        branch_name: str = "",
        city: str = "",
    ):
        self._branch_id = branch_id
        self._branch_name = branch_name
        self._city = city

    @property
    def branch_id(self) -> Optional[int]:
        return self._branch_id

    @branch_id.setter
    def branch_id(self, value: Optional[int]):
        self._branch_id = value

    @property
    def branch_name(self) -> str:
        return self._branch_name

    @branch_name.setter
    def branch_name(self, value: str):
        self._branch_name = value

    @property
    def city(self) -> str:
        return self._city

    @city.setter
    def city(self, value: str):
        self._city = value

    def __repr__(self) -> str:
        return f"Branch(branch_id={self._branch_id}, branch_name='{self._branch_name}', city='{self._city}')"
