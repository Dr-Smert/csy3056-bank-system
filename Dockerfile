# Runtime image for the CSY3056 AS1 banking system.
# Ships the application together with its test suite; running the
# container executes the full pytest suite as a smoke test of the artifact.
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src ./src
COPY tests ./tests
COPY pytest.ini .

CMD ["python", "-m", "pytest", "-q"]