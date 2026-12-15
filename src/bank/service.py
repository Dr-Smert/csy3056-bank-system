import logging
from . import account, errors
from decimal import Decimal

logger = logging.getLogger(__name__)
MAX_TRANSFER = Decimal("1000")

# Transfer money from one account to another
def transfer(sender_acc_number, recipient_acc_number, amount):
    if sender_acc_number == recipient_acc_number:
        raise errors.SameAccountError("Sender and recipient accounts are the same.")
    value = account.validate_amount(amount)
    if value > MAX_TRANSFER:
        raise errors.LimitExceededError(f"Transfer exceeds the limit of {MAX_TRANSFER}.")
    account.move_funds(sender_acc_number, recipient_acc_number, value)
    logger.info("Transfer %s from %s to %s",value,account.mask_account(sender_acc_number),account.mask_account(recipient_acc_number),)