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

# Negative transfer pulled money from the recipient
@pytest.mark.parametrize("amount", [-500, "-0.01", 0])
def test_with_non_positive_amount_moves_no_money(sender, recipient, amount):
    before = dict(account.accounts)
    with pytest.raises(InvalidAmountError):
        service.transfer(sender, recipient, amount)
    assert account.accounts == before

# Negative deposit acted as a withdraw
def test_negative_deposit_does_not_reduce_balance(funded_account):
    with pytest.raises(InvalidAmountError):
        account.deposit(funded_account, -100)
    assert account.get_balance(funded_account) == Decimal("100")
