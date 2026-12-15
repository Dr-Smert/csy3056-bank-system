#Regression tests: one test per defect that was found and fixed
from decimal import Decimal
import pytest
from src.bank import account, service
from src.bank.errors import InvalidAmountError

# deposit() used accounts.update and  the balance
def test_deposit_adds_instead_of_overwriting(empty_account):
    account.deposit(empty_account, 100)
    account.deposit(empty_account, 100)
    assert account.get_balance(empty_account) == Decimal("200")

