from typing import Optional
from dao.interfaces import ICustomerService
from entity.customer import Customer
from exception.exceptions import DuplicateCustomerError
from util.db_connection import DBConnection


class CustomerService(ICustomerService):
    connection = None

    def __init__(self, connection=None):
        if connection is not None:
            CustomerService.connection = connection
        elif CustomerService.connection is None:
            CustomerService.connection = DBConnection.get_connection()

    def _map_row(self, row) -> Customer:
        return Customer(
            customer_id=row[0],
            first_name=row[1],
            last_name=row[2],
            email=row[3],
            national_id=row[4],
        )

    def get_customer_by_id(self, customer_id: int) -> Optional[Customer]:
        cursor = CustomerService.connection.cursor()
        try:
            query = "SELECT CustomerID, FirstName, LastName, Email, NationalID FROM Customer WHERE CustomerID = %s"
            cursor.execute(query, (customer_id,))
            row = cursor.fetchone()
            return self._map_row(row) if row else None
        finally:
            cursor.close()

    def get_customer_by_national_id(self, national_id: str) -> Optional[Customer]:
        cursor = CustomerService.connection.cursor()
        try:
            query = "SELECT CustomerID, FirstName, LastName, Email, NationalID FROM Customer WHERE NationalID = %s"
            cursor.execute(query, (national_id,))
            row = cursor.fetchone()
            return self._map_row(row) if row else None
        finally:
            cursor.close()

    def register_customer(self, customer_data: Customer) -> Customer:
        existing = self.get_customer_by_national_id(customer_data.national_id)
        if existing is not None:
            raise DuplicateCustomerError(
                f"A customer with NationalID '{customer_data.national_id}' is already registered."
            )

        cursor = CustomerService.connection.cursor()
        try:
            query = (
                "INSERT INTO Customer (FirstName, LastName, Email, NationalID) "
                "VALUES (%s, %s, %s, %s)"
            )
            cursor.execute(
                query,
                (
                    customer_data.first_name,
                    customer_data.last_name,
                    customer_data.email,
                    customer_data.national_id,
                ),
            )
            CustomerService.connection.commit()
            customer_data.customer_id = cursor.lastrowid
            return customer_data
        except Exception:
            CustomerService.connection.rollback()
            raise
        finally:
            cursor.close()

    def update_customer(self, customer_data: Customer) -> bool:
        cursor = CustomerService.connection.cursor()
        try:
            query = (
                "UPDATE Customer SET FirstName = %s, LastName = %s, Email = %s, NationalID = %s "
                "WHERE CustomerID = %s"
            )
            cursor.execute(
                query,
                (
                    customer_data.first_name,
                    customer_data.last_name,
                    customer_data.email,
                    customer_data.national_id,
                    customer_data.customer_id,
                ),
            )
            CustomerService.connection.commit()
            return cursor.rowcount > 0
        except Exception:
            CustomerService.connection.rollback()
            raise
        finally:
            cursor.close()

    def delete_customer(self, customer_id: int) -> bool:
        cursor = CustomerService.connection.cursor()
        try:
            query = "DELETE FROM Customer WHERE CustomerID = %s"
            cursor.execute(query, (customer_id,))
            CustomerService.connection.commit()
            return cursor.rowcount > 0
        except Exception:
            CustomerService.connection.rollback()
            raise
        finally:
            cursor.close()
