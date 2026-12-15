# Bank System — CSY3056 AS1

Small Python banking system (accounts, deposits, withdrawals, transfers)
implemented for the CSY3056 DevOps assessment, with pytest tests, a Jenkins
CI/CD pipeline and a Docker image. Amounts use `decimal.Decimal`, domain
errors are exceptions from `src/bank/errors.py`; deposits are capped at
10 000 and transfers at 1 000.

## Setup and tests

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest
```

The suite in `tests/` contains unit, integration and regression tests.

## Docker

```bash
docker build -t csy3056-bank-system .
docker run --rm csy3056-bank-system
```

Running the image executes the pytest suite as a smoke test.

## CI/CD

The `Jenkinsfile` runs a five-stage pipeline: checkout, set up an isolated
Python venv, run pytest (the build fails on any failed test), build the
Docker image and smoke-test it.

## Structure

`src/bank/` — account.py, service.py, errors.py, main.py. `tests/` — pytest
suites and fixtures. `Dockerfile` and `Jenkinsfile` — container image and
CI pipeline.