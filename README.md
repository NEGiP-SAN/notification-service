# Notification Microservice

A backend notification microservice built with **FastAPI** that handles notification creation, persistence, and asynchronous delivery using **PostgreSQL, Redis, and Celery**.

## Features

- Create and manage notifications through REST APIs.
- Send emails asynchronously using Celery workers.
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
| Pytest | Automated testing |
| uv | Dependency management |

## Architecture

The application separates API requests from notification delivery.

1. The client sends a notification request.
2. FastAPI validates the request and saves the notification in PostgreSQL with `PENDING` status.
3. A Celery task is dispatched with the notification ID.
4. Redis acts as the message broker.
5. A Celery worker retrieves the notification and processes delivery.
6. The notification status is updated to `SENT` or `FAILED`.

PostgreSQL remains the source of truth, while Redis handles task messaging.

## Project Structure

```text
notification-microservice/
│
├── app/
│   ├── core/
│   ├── db/
│   ├── notifications/
│   │   └── channels/
│   │       └── email/
│   ├── workers/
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

- Docker Desktop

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

Update the values in `.env` with your database, Redis, and SMTP credentials.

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

## Notification Statuses

| Status | Description |
|---|---|
| PENDING | Waiting for processing |
| PROCESSING | Currently being processed |
| SENT | Successfully delivered |
| FAILED | Delivery failed |

## Testing

Run the test suite:

```bash
uv run pytest
```

Run with verbose output:

```bash
uv run pytest -v
```

The tests cover API endpoints, business logic, database operations, email delivery, and background tasks.

## Design Considerations

- **Layered architecture:** Separates routes, schemas, services, repositories, and models.
- **Independent workers:** Celery workers use their own database sessions.
- **Persistent storage:** PostgreSQL stores notification records and delivery statuses.
- **Extensible channels:** New delivery channels can be added without changing the core notification logic.

## Future Improvements

- Transactional outbox pattern.
- Improved idempotency.
- Exponential retry backoff.
- Dead-letter handling.
- Task monitoring and observability.
- SMS and push notification support.
- Rate limiting and delivery throttling.

## License

Developed for learning and portfolio purposes.