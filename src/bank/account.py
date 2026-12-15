import logging
from . import errors
from decimal import Decimal, InvalidOperation
logger = logging.getLogger(__name__)
MAX_DEPOSIT = Decimal("10000")

# All accounts and their money
accounts = {}

# Returns amount if it is a valid amount
# Raises InvalidAmountError if the amount is incorrect
def validate_amount(amount):
    if isinstance(amount, bool) or not isinstance(amount, (int, float, str, Decimal)):
        raise errors.InvalidAmountError(f"Unsupported amount type: {type(amount).__name__}.")
    try:
        value = Decimal(str(amount))
    except InvalidOperation:
        raise errors.InvalidAmountError(f"Amount is not a number: {amount!r}.") from None
    if not value.is_finite():
        raise errors.InvalidAmountError("Amount must be a finite number.")
    if value <= 0:
        raise errors.InvalidAmountError("Amount must be greater than zero.")
    if value.normalize().as_tuple().exponent < -2:
        raise errors.InvalidAmountError("Amount cannot have more than 2 decimal places.")
    return value

# Raise InvalidAccountNumberError if empty string for acc_number
def validate_account_number(acc_number):
    if not isinstance(acc_number, str) or not acc_number.strip():
        raise errors.InvalidAccountNumberError("Account number must be a non-empty string.")

# Raise AccountNotFoundError if the account does not exist
def require_account(acc_number):
    validate_account_number(acc_number)
    if acc_number not in accounts:
        raise errors.AccountNotFoundError(f"Account {mask_account(acc_number)} does not exist.")

# Safety feature that shows only 4 last digits
def mask_account(acc_number):return "****" + str(acc_number)[-4:]

#Create an empty account and raises AccountExistsError if it already exist
def create_account(acc_number):
    validate_account_number(acc_number)
    if acc_number in accounts:
        raise errors.AccountExistsError(f"Account {mask_account(acc_number)} already exists.")
    accounts[acc_number] = Decimal("0.00")
    logger.info("Account created: %s", mask_account(acc_number))

# Return current balance
def get_balance(acc_number):
    require_account(acc_number)
    return accounts[acc_number]

# Add money to an account raises LimitExceededError if amount is above MAX_DEPOSIT
def deposit(acc_number, amount):
    value = validate_amount(amount)
    require_account(acc_number)
    if value > MAX_DEPOSIT:
        raise errors.LimitExceededError(f"Deposit exceeds the limit of {MAX_DEPOSIT}.")
    accounts[acc_number] += value
    logger.info("Deposit %s to %s", value, mask_account(acc_number))
    return accounts[acc_number]

# Take money from account raises InsufficientFundsError if balance is lower than amount
def withdraw(acc_number, amount):
    value = validate_amount(amount)
    require_account(acc_number)
    if accounts[acc_number] < value:
        raise errors.InsufficientFundsError(f"Account {mask_account(acc_number)} does not have enough money.")
    accounts[acc_number] -= value
    logger.info("Withdrawal %s from %s", value, mask_account(acc_number))
    return accounts[acc_number]

# Move money between two existing accounts
def move_funds(sender_acc_number, recipient_acc_number, amount):
    value = validate_amount(amount)
    require_account(sender_acc_number)
    require_account(recipient_acc_number)
    if accounts[sender_acc_number] < value:
        raise errors.InsufficientFundsError(f"Account {mask_account(sender_acc_number)} does not have enough money.")
    accounts[sender_acc_number] -= value
    accounts[recipient_acc_number] += value
