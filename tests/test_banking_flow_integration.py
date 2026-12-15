#Integration tests: account.py and service.py
import random
from decimal import Decimal
from src.bank import account,service
from src.bank.errors import AccountNotFoundError,BankError,InsufficientFundsError,InvalidAmountError


def test_typical_customer_scenario():
    account.create_account("ACC-ALICE")
    account.create_account("ACC-BOB")
    account.deposit("ACC-ALICE", 1000)
    account.withdraw("ACC-ALICE", "250.50")
    service.transfer("ACC-ALICE", "ACC-BOB", 300)
    service.transfer("ACC-BOB", "ACC-ALICE", "49.99")
    assert account.get_balance("ACC-ALICE") == Decimal("499.49")
    assert account.get_balance("ACC-BOB") == Decimal("250.01")

def test_rejected_operations_do_not_affect_later_ones():
    account.create_account("ACC-A")
    account.create_account("ACC-B")
    account.deposit("ACC-A", 100)
    try:
        service.transfer("ACC-A", "ACC-B", 500)
    except InsufficientFundsError:
        pass
    try:
        account.withdraw("ACC-A", -1)
    except InvalidAmountError:
        pass
    try:
        service.transfer("ACC-A", "ACC-NOPE", 10)
    except AccountNotFoundError:
        pass
    service.transfer("ACC-A", "ACC-B", 40)
    assert account.get_balance("ACC-A") == Decimal("60")
    assert account.get_balance("ACC-B") == Decimal("40")

# Test for 500 random operations most should be invalid
def test_random_operations_keep_money_consistent():
    rng = random.Random(12345)
    ids = ["ACC-A", "ACC-B", "ACC-C", "ACC-D"]
    for acc_id in ids: account.create_account(acc_id)

    amounts = ["0.01", "1", "49.99", "500", "1000", "1000.01","10000", "10000.01", "0", "-5", "0.001",]
    expected_total = Decimal("0")

    for i in range(500):
        operation = rng.choice(["deposit", "withdraw", "transfer"])
        amount = rng.choice(amounts)
        first, second = rng.choice(ids), rng.choice(ids)
        try:
            if operation == "deposit":
                account.deposit(first, amount)
                expected_total += Decimal(amount)
            elif operation == "withdraw":
                account.withdraw(first, amount)
                expected_total -= Decimal(amount)
            else:
                service.transfer(first, second, amount)
        except BankError:
            pass

        balances = [account.get_balance(acc_id) for acc_id in ids]
        assert all(balance >= 0 for balance in balances)
        assert sum(balances) == expected_total