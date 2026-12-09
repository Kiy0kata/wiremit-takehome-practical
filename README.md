Wiremit Money Transfer API

A money transfer service built with Python, FastAPI, and PostgreSQL.

Features

- Create money transfers.
- Calculate transfer fees at 3%, with a minimum fee of $2.
- Retrieve a transfer by ID.
- Cancel pending transfers.
- List customer transfers, with optional status filtering.
- Validate customers, recipients, and transfer amounts.
- Automated tests using pytest.
- Docker and Docker Compose support.
- GitHub Actions CI workflow.

Technology Stack

- Python 3.12
- FastAPI
- PostgreSQL 16
- psycopg
- Docker
- Docker Compose
- pytest

Project Structure

app/              Application source code
database/         Database schema, seed data, and SQL queries
tests/            Automated tests
.github/workflows GitHub Actions CI
Dockerfile        API container configuration
docker-compose.yml
requirements.txt
.env.example
README.md

Setup

1. Clone the repository.
2. Create a ".env" file using ".env.example" as a template.
3. Configure your database credentials.

Run with Docker

Start the services:

docker compose up --build -d

Check running containers:

docker compose ps

Open the API documentation:

http://localhost:8000/docs

Check the health endpoint:

http://localhost:8000/health

Stop the services:

docker compose down

Run Tests

Install dependencies:

pip install -r requirements.txt

Run automated tests:

python -m pytest -v

API Endpoints

Method| Endpoint| Description
GET| "/health"| Health check
POST| "/transfers"| Create a transfer
GET| "/transfers/{id}"| Retrieve a transfer
PATCH| "/transfers/{id}/cancel"| Cancel a pending transfer
GET| "/customers/{id}/transfers"| List customer transfers

Transfer Fee

The service charges 3% of the transfer amount, with a minimum fee of $2.00.

Examples:

Amount| Fee
$10.00| $2.00
$50.00| $2.00
$100.00| $3.00
$1,000.00| $30.00

Transfer Validation

- Customer must exist.
- Recipient must belong to the specified customer.
- Transfer amount must be between $10 and $1,000.
- New transfers are created with "PENDING" status.
- Only pending transfers can be cancelled.

Transfer Statuses

- PENDING
- PAID
- FAILED
- CANCELLED

CI

GitHub Actions automatically installs dependencies and runs the automated tests on pushes and pull requests.

Notes

The database schema and sample-data initialization should be verified after deployment. The sample-data initialization currently needs troubleshooting.

Author

Wiremit Graduate Trainee Engineering Practical Submission