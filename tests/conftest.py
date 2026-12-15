import pytest
from src.bank import account

# Start every test with an empty accounts
@pytest.fixture(autouse=True)
def clean_accounts():
    account.accounts.clear()
    yield
    account.accounts.clear()

# Existing account with balance = 0
@pytest.fixture
def empty_account():
    account.create_account("ACC-0001")
    return "ACC-0001"

# Existing account with balance = 100
@pytest.fixture
def funded_account():
    account.create_account("ACC-0002")
    account.deposit("ACC-0002", 100)
    return "ACC-0002"

# Send transfer 5000.00 for limit test
@pytest.fixture
def sender():
    account.create_account("ACC-1001")
    account.deposit("ACC-1001", 5000)
    return "ACC-1001"

# Recipient transfer with balance = 0
@pytest.fixture
def recipient():
    account.create_account("ACC-2002")
    return "ACC-2002"
