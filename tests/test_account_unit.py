#Unit tests for account.py
from decimal import Decimal
import pytest
from src.bank import account
from src.bank.errors import AccountExistsError,AccountNotFoundError,InsufficientFundsError,InvalidAccountNumberError,InvalidAmountError,LimitExceededError

# Inputs that validate_amount() every operation must reject
INVALID_AMOUNTS = [pytest.param(0, id="zero"),pytest.param(-5, id="negative-int"),pytest.param("-0.01", id="negative-string"),pytest.param("0.001", id="three-decimals"),
    pytest.param(1.234, id="float-three-decimals"),pytest.param("abc", id="text"),pytest.param("", id="empty-string"),pytest.param(None, id="none"),
    pytest.param(True, id="bool"),pytest.param(float("nan"), id="nan"),pytest.param(float("inf"), id="infinity"),pytest.param([], id="list")]

@pytest.mark.parametrize("raw, expected",[pytest.param(100, "100", id="int"),pytest.param("0.01", "0.01", id="smallest-valid-amount"),pytest.param("19.99", "19.99", id="two-decimals"),
        pytest.param(0.1, "0.1", id="float-converted-exactly"),pytest.param(Decimal("2.50"), "2.5", id="decimal"),pytest.param("5.100", "5.1", id="trailing-zeros-allowed")])

def test_validate_amount_accepts_valid_values(raw, expected):
    assert account.validate_amount(raw) == Decimal(expected)

@pytest.mark.parametrize("raw", INVALID_AMOUNTS)
def test_validate_amount_rejects_invalid_values(raw):
    with pytest.raises(InvalidAmountError):
        account.validate_amount(raw)

def test_new_account_starts_with_zero_balance():
    account.create_account("ACC-0001")
    assert account.get_balance("ACC-0001") == Decimal("0")

def test_creating_duplicate_account_fails_and_keeps_balance(funded_account):
    with pytest.raises(AccountExistsError):
        account.create_account(funded_account)
    assert account.get_balance(funded_account) == Decimal("100")

@pytest.mark.parametrize("bad_number",[pytest.param("", id="empty"),pytest.param("   ", id="spaces-only"),pytest.param(None, id="none"),pytest.param(12345, id="number-not-string")])

def test_create_account_rejects_invalid_account_number(bad_number):
    with pytest.raises(InvalidAccountNumberError):
        account.create_account(bad_number)
    assert account.accounts == {}

def test_get_balance_of_unknown_account_fails():
    with pytest.raises(AccountNotFoundError):
        account.get_balance("ACC-9999")

@pytest.mark.parametrize("number, masked",[("ACC-0001", "****0001"), ("12", "****12")])

def test_mask_account_hides_all_but_last_four_characters(number, masked):
    assert account.mask_account(number) == masked

def test_deposit_adds_to_existing_balance_and_returns_it(funded_account):
    new_balance = account.deposit(funded_account, "50.25")
    assert new_balance == Decimal("150.25")
    assert account.get_balance(funded_account) == Decimal("150.25")


def test_deposits_have_no_rounding_errors(empty_account):
    for _ in range(3):
        account.deposit(empty_account, 0.10)
    assert account.get_balance(empty_account) == Decimal("0.30")

@pytest.mark.parametrize("amount",[pytest.param("0.01", id="minimum-amount"),pytest.param(account.MAX_DEPOSIT, id="exactly-the-limit")])

def test_deposit_boundaries_are_accepted(empty_account, amount):
    account.deposit(empty_account, amount)
    assert account.get_balance(empty_account) == Decimal(amount)

def test_deposit_just_above_limit_is_rejected(empty_account):
    with pytest.raises(LimitExceededError):
        account.deposit(empty_account, account.MAX_DEPOSIT + Decimal("0.01"))
    assert account.get_balance(empty_account) == Decimal("0")

@pytest.mark.parametrize("raw", INVALID_AMOUNTS)
def test_deposit_rejects_invalid_amount_and_keeps_balance(funded_account, raw):
    with pytest.raises(InvalidAmountError):
        account.deposit(funded_account, raw)
    assert account.get_balance(funded_account) == Decimal("100")

def test_deposit_to_unknown_account_fails():
    with pytest.raises(AccountNotFoundError):
        account.deposit("ACC-9999", 10)

def test_withdraw_reduces_balance_and_returns_it(funded_account):
    new_balance = account.withdraw(funded_account, 30)
    assert new_balance == Decimal("70")
    assert account.get_balance(funded_account) == Decimal("70")

def test_withdraw_exactly_the_whole_balance_is_allowed(funded_account):
    assert account.withdraw(funded_account, "100.00") == Decimal("0")

def test_withdraw_one_cent_more_than_balance_is_rejected(funded_account):
    with pytest.raises(InsufficientFundsError):
        account.withdraw(funded_account, "100.01")
    assert account.get_balance(funded_account) == Decimal("100")

def test_withdraw_from_empty_account_is_rejected(empty_account):
    with pytest.raises(InsufficientFundsError):
        account.withdraw(empty_account, "0.01")

@pytest.mark.parametrize("raw", INVALID_AMOUNTS)
def test_withdraw_rejects_invalid_amount_and_keeps_balance(funded_account, raw):
    with pytest.raises(InvalidAmountError):
        account.withdraw(funded_account, raw)
    assert account.get_balance(funded_account) == Decimal("100")

def test_withdraw_from_unknown_account_fails():
    with pytest.raises(AccountNotFoundError):
        account.withdraw("ACC-9999", 10)