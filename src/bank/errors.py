class BankError(Exception):
    """Base class for errors."""
class InvalidAmountError(BankError):
    """Amount is not a positive number."""
class InvalidAccountNumberError(BankError):
    """Account number can't be empty string."""
class AccountNotFoundError(BankError):
    """Account does not exist."""
class AccountExistsError(BankError):
    """Account already exists."""
class InsufficientFundsError(BankError):
    """Account balance is lower than requested amount."""
class LimitExceededError(BankError):
    """Amount is too big."""
class SameAccountError(BankError):
    """Sender and recipient are the same account."""
