class BankSphereError(Exception):
    """Base exception for all BankSphere domain and infrastructure errors."""


class InsufficientBalanceError(BankSphereError):
    """Thrown when a withdrawal or transfer exceeds available balance (including overdraft)."""


class InvalidTransactionAmountError(BankSphereError):
    """Thrown when a transaction is created with a zero or negative amount."""


class AccountFrozenError(BankSphereError):
    """Thrown when a transaction is attempted on a Frozen or Closed account."""


class DuplicateCustomerError(BankSphereError):
    """Thrown when registering a customer with an existing NationalID."""


class CardExpiredError(BankSphereError):
    """Thrown when authorizing a transaction with an expired or blocked card."""


class AccountNotFoundError(BankSphereError):
    """Thrown when a requested account ID does not exist."""


class SuspiciousActivityError(BankSphereError):
    """Thrown when a transaction pattern matches a configured fraud rule."""


class DatabaseConnectionError(BankSphereError):
    """Thrown when there is an issue establishing or using a database connection."""
