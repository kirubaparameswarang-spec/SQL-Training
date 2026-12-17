\# Customer Management API



A REST API built with FastAPI for managing customer records, API-key authentication, and secure webhook processing.



\## Features



\- Create, list, retrieve, update, and delete customers.

\- API-key authentication using the `X-API-Key` header.

\- Customer search and pagination.

\- Webhook receiver with HMAC-SHA256 signature validation.

\- Background processing for accepted webhook events.

\- SQLAlchemy database integration.

\- Automated integration tests using pytest.



\## Project Structure



```text

Customer Management API/

├── src/

│   ├── main.py

│   ├── auth.py

│   ├── config.py

│   ├── database.py

│   ├── models/

│   ├── routers/

│   └── schemas/

├── tests/

│   ├── conftest.py

│   └── test\_api.py

├── alembic/

├── .env.example

├── .gitignore

├── alembic.ini

└── README.md

```



\## Setup



1\. Create and activate a virtual environment.

2\. Install dependencies:



```bash

pip install fastapi uvicorn sqlalchemy psycopg2-binary alembic python-dotenv pydantic-settings httpx pytest pytest-cov email-validator requests

```



3\. Configure your local `.env` file using `.env.example` as a reference. Set the database URL, API key, and webhook secret.

4\. Ensure PostgreSQL is running and the configured database exists.



\## Run the API



```bash

uvicorn src.main:app --reload

```



API documentation:



`http://127.0.0.1:8000/docs`



Health endpoint:



`http://127.0.0.1:8000/health`



\## API Endpoints



| Method | Endpoint | Description |

|---|---|---|

| POST | `/customers/` | Create customer |

| GET | `/customers/` | List customers |

| GET | `/customers/{customer\_id}` | Get customer |

| PUT | `/customers/{customer\_id}` | Update customer |

| DELETE | `/customers/{customer\_id}` | Delete customer |

| POST | `/webhooks/customer-events` | Receive customer webhook |

| GET | `/health` | Health check |



Customer endpoints require the `X-API-Key` header.



\## Webhook Security



The webhook endpoint validates incoming requests using HMAC-SHA256 signatures and constant-time comparison. Requests with missing or invalid signatures are rejected.



\## Testing



Run integration tests:



```bash

python -m pytest tests/ -v

```



Run tests with coverage:



```bash

python -m pytest --cov=src --cov-report=term-missing

```



Generate an HTML coverage report:



```bash

python -m pytest --cov=src --cov-report=html

```



Open the report at `htmlcov/index.html`.



\## Test Results



\- 14 integration tests passed.

\- Total code coverage: 89%.

\- Webhook tests cover valid, tampered, and missing signatures.



\## Security Notes



\- Do not commit `.env` or expose API keys and webhook secrets.

\- Use `.env.example` for configuration documentation.

\- Keep credentials and database connection details private.



