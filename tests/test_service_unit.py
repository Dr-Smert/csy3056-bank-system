#Unit tests for service.py

from decimal import Decimal
import pytest
from src.bank import account, service
from src.bank.errors import AccountNotFoundError,BankError,InsufficientFundsError,InvalidAmountError,LimitExceededError,SameAccountError

def test_transfer_moves_money_between_accounts(sender, recipient):
    service.transfer(sender, recipient, 200)
    assert account.get_balance(sender) == Decimal("4800")
    assert account.get_balance(recipient) == Decimal("200")

def test_transfer_with_cents_is_exact(sender, recipient):
    service.transfer(sender, recipient, "0.01")
    assert account.get_balance(sender) == Decimal("4999.99")
    assert account.get_balance(recipient) == Decimal("0.01")

def test_transfer_of_exactly_the_limit_is_allowed(sender, recipient):
    service.transfer(sender, recipient, service.MAX_TRANSFER)
    assert account.get_balance(recipient) == service.MAX_TRANSFER

def test_transfer_just_above_the_limit_is_rejected(sender, recipient):
    before = dict(account.accounts)
    with pytest.raises(LimitExceededError):
        service.transfer(sender, recipient, service.MAX_TRANSFER + Decimal("0.01"))
    assert account.accounts == before

def test_transfer_of_the_entire_balance_is_allowed(recipient):
    account.create_account("ACC-3003")
    account.deposit("ACC-3003", "99.99")
    service.transfer("ACC-3003", recipient, "99.99")
    assert account.get_balance("ACC-3003") == Decimal("0")

def test_transfer_one_cent_more_than_balance_is_rejected(recipient):
    account.create_account("ACC-3003")
    account.deposit("ACC-3003", "99.99")
    before = dict(account.accounts)
    with pytest.raises(InsufficientFundsError):
        service.transfer("ACC-3003", recipient, "100.00")
    assert account.accounts == before


@pytest.mark.parametrize("raw",[pytest.param(0, id="zero"),pytest.param(-100, id="negative"),pytest.param("0.001", id="three-decimals"),pytest.param("abc", id="text"),
        pytest.param(None, id="none"),pytest.param(True, id="bool"),pytest.param(float("nan"), id="nan")])

def test_transfer_rejects_invalid_amount_and_keeps_balances(sender, recipient, raw):
    before = dict(account.accounts)
    with pytest.raises(InvalidAmountError):
        service.transfer(sender, recipient, raw)
    assert account.accounts == before

def test_transfer_to_the_same_account_is_rejected(sender):
    before = dict(account.accounts)
    with pytest.raises(SameAccountError):
        service.transfer(sender, sender, 10)
    assert account.accounts == before

def test_transfer_from_unknown_sender_is_rejected(recipient):
    with pytest.raises(AccountNotFoundError):
        service.transfer("ACC-9999", recipient, 10)
    assert account.get_balance(recipient) == Decimal("0")

def test_transfer_to_unknown_recipient_is_rejected_and_sender_keeps_money(sender):
    before = dict(account.accounts)
    with pytest.raises(AccountNotFoundError):
        service.transfer(sender, "ACC-9999", 10)
    assert account.accounts == before

def test_transfer_with_insufficient_funds_is_rejected(recipient):
    account.create_account("ACC-3003")
    account.deposit("ACC-3003", 50)
    before = dict(account.accounts)
    with pytest.raises(InsufficientFundsError):
        service.transfer("ACC-3003", recipient, 100)
    assert account.accounts == before

def test_every_transfer_error_can_be_caught_as_bank_error(sender):
    with pytest.raises(BankError):
        service.transfer(sender, sender, 10)