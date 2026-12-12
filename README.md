# Notification Microservice

A backend notification microservice built with **FastAPI** that handles notification creation, persistence, and asynchronous delivery using **PostgreSQL, Redis, and Celery**.

## Features

- Create and manage notifications through REST APIs.
- Send emails asynchronously using Celery workers.
- Send SMS notifications using the Twilio API.
- Store notification records and delivery statuses in PostgreSQL.
- Retry failed background tasks.
- Support a modular, channel-based delivery architecture.
- Manage database migrations with Alembic.
- Validate requests and responses using Pydantic.
- Automated testing with Pytest.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Programming language |
| FastAPI | REST API framework |
| PostgreSQL | Database |
| SQLAlchemy | Asynchronous ORM |
| Alembic | Database migrations |
| Pydantic | Data validation |
| Redis | Message broker |
| Celery | Background task processing |
| aiosmtplib | Asynchronous SMTP email delivery |
| Twilio Python SDK | SMS delivery |
| Pytest | Automated testing |
| uv | Dependency management |

## Architecture

The application separates API requests from notification delivery.

1. The client sends a notification request.
2. FastAPI validates the request and saves the notification in PostgreSQL with `PENDING` status.
3. A Celery task is dispatched with the notification ID.
4. Redis acts as the message broker.
5. A Celery worker retrieves the notification and processes delivery through the appropriate channel service.
6. The channel service communicates with the corresponding provider:
   - **Email:** SMTP using aiosmtplib.
   - **SMS:** Twilio API.
7. The notification status is updated to `SENT` or `FAILED`.

PostgreSQL remains the source of truth, while Redis handles task messaging.

## Project Structure

```text
notification-microservice/
│
├── app/
│   ├── core/
│   ├── db/
│   ├── notifications/
│   │   ├── channels/
│   │   │   ├── email/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── provider.py
│   │   │   │   └── service.py
│   │   │   │
│   │   │   └── sms/
│   │   │       ├── __init__.py
│   │   │       ├── provider.py
│   │   │       └── service.py
│   │   │
│   │   ├── models.py
│   │   ├── repository.py
│   │   ├── schemas.py
│   │   └── service.py
│   │
│   ├── workers/
│   │   ├── celery_app.py
│   │   ├── database.py
│   │   └── tasks.py
│   │
│   └── main.py
│
├── tests/
├── migrations/
├── .env.example
├── .gitignore
├── alembic.ini
├── compose.yaml
├── Dockerfile
├── pyproject.toml
├── uv.lock
└── README.md
```

## Getting Started

### Prerequisites

- Python
- uv
- Docker Desktop
- Twilio account (for SMS delivery)
- SMTP credentials (for email delivery)

### 1. Clone the Repository

```bash
git clone https://github.com/NEGiP-SAN/notification-service.git
cd notification-microservice
```

### 2. Configure Environment Variables

Create your local environment file:

```bash
cp .env.example .env
```

Update the values in `.env` with your database, Redis, SMTP, and Twilio credentials.

Example:

```env
# Database
DATABASE_URL=postgresql+asyncpg://user:password@db:5432/notifications

# Redis
REDIS_URL=redis://redis:6379/0

# Email Configuration
MAIL_SERVER=smtp.example.com
MAIL_PORT=587
MAIL_USERNAME=your_email@example.com
MAIL_PASSWORD=your_email_password
MAIL_FROM=your_email@example.com
MAIL_USE_TLS=true

# Twilio SMS Configuration
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=+1234567890
```

**Important:**
- Replace all example values with your actual credentials.
- Twilio credentials are required only when using SMS delivery.
- Phone numbers should use international E.164 format (for example, `+919876543210`).

### 3. Start the Services

```bash
docker compose up --build -d
```

This starts:

- FastAPI backend
- Celery worker
- Redis

### 4. Run Database Migrations

```bash
docker compose exec backend uv run alembic upgrade head
```

### 5. Verify Services

```bash
docker compose ps
```

View logs:

```bash
docker compose logs -f backend
docker compose logs -f celery_worker
docker compose logs -f redis
```

### 6. Access the API

- API: http://localhost:8080
- Swagger documentation: http://localhost:8080/docs

### 7. Stop Services

```bash
docker compose down
```

To remove containers and associated volumes:

```bash
docker compose down -v
```

**Note:** Removing volumes also deletes their stored data.

## Notification Channels

The service currently supports the following delivery channels:

| Channel | Provider | Delivery Method |
|---|---|---|
| EMAIL | SMTP | aiosmtplib |
| SMS | Twilio | Twilio Python SDK |

Each channel has its own provider and service implementation, keeping delivery logic independent and making it easier to introduce additional notification channels.

## Notification Statuses

| Status | Description |
|---|---|
| PENDING | Waiting for processing |
| PROCESSING | Currently being processed |
| SENT | Successfully accepted by the delivery provider |
| FAILED | Delivery failed |

**Note:** For SMS, a successful Twilio API response indicates that the message was accepted for processing. It does not necessarily mean that the recipient has received it. Actual delivery tracking can be implemented using Twilio status callbacks.

## Testing

Run the test suite:

```bash
uv run pytest
```

Run with verbose output:

```bash
uv run pytest -v
```

The tests cover:

- API endpoints
- Business logic
- Database operations
- Email delivery
- SMS delivery
- Background tasks

External email and SMS providers should be mocked during automated tests to avoid sending actual messages.

## Design Considerations

- **Layered architecture:** Separates routes, schemas, services, repositories, and models.
- **Independent workers:** Celery workers use their own database sessions.
- **Persistent storage:** PostgreSQL stores notification records and delivery statuses.
- **Asynchronous delivery:** Redis and Celery handle background notification processing.
- **Provider abstraction:** Each channel communicates with its external provider through a dedicated provider class.
- **Extensible channels:** New delivery channels can be added without significantly changing the core notification logic.

## Future Improvements

- Push notification support.
- In-app notification delivery.
- Transactional outbox pattern.
- Improved idempotency.
- Exponential retry backoff.
- Dead-letter handling.
- Task monitoring and observability.
- SMS delivery-status callbacks.
- Rate limiting and delivery throttling.

## License

Developed for learning and portfolio purposes.