# Notification Microservice

A backend notification microservice built with **FastAPI** that manages notification creation, persistence, and asynchronous delivery through multiple notification channels.

The service uses **PostgreSQL** for persistent storage and **Redis + Celery** for background task processing, allowing notification delivery to happen independently of incoming API requests.

## Features

- **Notification Management:** Create and manage notifications through REST APIs.
- **Asynchronous Delivery:** Process notification delivery in the background using Celery workers.
- **Email Notifications:** Deliver notifications through an email provider using a modular channel-based architecture.
- **Persistent Storage:** Store notification records and delivery statuses in PostgreSQL.
- **Background Task Queue:** Use Redis as the Celery message broker.
- **Retry Mechanism:** Automatically retry failed background tasks.
- **Database Migrations:** Manage database schema changes using Alembic.
- **Input Validation:** Validate API requests and responses using Pydantic.
- **Automated Testing:** Test application logic, database operations, API endpoints, and notification delivery.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| FastAPI | REST API framework |
| PostgreSQL | Persistent database |
| SQLAlchemy | Asynchronous ORM |
| Alembic | Database migrations |
| Pydantic | Data validation and settings |
| Redis | Message broker |
| Celery | Background task processing |
| aiosmtplib | Email delivery |
| Pytest | Automated testing |
| uv | Dependency management |

## Architecture

The application separates notification management from notification delivery.

When a client creates a notification, the API stores it in PostgreSQL and dispatches a background task to Celery. Redis acts as the message broker, and a Celery worker retrieves and processes pending notification tasks.

### Notification Lifecycle

1. A client sends a notification creation request to the FastAPI application.
2. The `NotificationService` validates and processes the request.
3. The notification is saved in PostgreSQL with a `PENDING` status.
4. After the database transaction is committed, a Celery task is dispatched with the notification ID.
5. Redis temporarily holds the queued task.
6. A Celery worker receives the task and retrieves the notification from PostgreSQL.
7. The worker invokes the appropriate notification channel service.
8. The notification delivery status is updated to `SENT` or `FAILED`.

### System Architecture

```text
Router
  |
  v
NotificationService
  |
  |-- Save notification
  |
  |-- Commit transaction
  |
  |-- Dispatch Celery task
  |
  v
Return notification
```

### Why Redis and Celery?

Sending emails directly inside an API request can increase response times and make the API dependent on the availability and response speed of external email providers.

Celery moves this work into background workers.

Redis acts as the message broker that transports tasks between the FastAPI application and Celery workers.

This provides:

- Faster API responses.
- Independent background processing.
- Task retry capabilities.
- Separation between API handling and notification delivery.
- The ability to scale workers independently of the API application.

## Project Structure

```text
notification-microservice/
│
├── app/
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   └── exceptions.py
│   │
│   ├── notifications/
│   │   ├── channels/
│   │   │   └── email/
│   │   │       ├── service.py
│   │   │       └── provider.py
│   │   │
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── repository.py
│   │   ├── service.py
│   │   └── routes.py
│   │
│   ├── workers/
│   │   ├── __init__.py
│   │   ├── celery_app.py
│   │   └── tasks.py
│   │
│   └── main.py
│
├── tests/
│   ├── notifications/
│   └── ...
│
├── migrations/
│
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

Make sure you have the following installed:

- Docker Desktop

### 1. Clone the Repository

```bash
git clone https://github.com/NEGiP-SAN/notification-service
cd notification-microservice
```

### 2. Configure Environment Variables

Create a `.env.docker` file in the project root containing the environment variables required by the application.

Configure your Redis connection URL:

```env
REDIS_URL=redis://redis:6379/0
```

Add your PostgreSQL connection URL and email provider configuration as well.

**Important:** When running through Docker Compose, use the appropriate service hostname for container-to-container connections. For Redis, that hostname is `redis`.

### 3. Build and Start the Services

Run:

```bash
docker compose up --build -d
```

This builds the application image and starts the following services:

- **Backend:** Runs the FastAPI application.
- **Redis:** Acts as the Celery message broker.
- **Celery Worker:** Processes background notification tasks.

Redis uses a Docker-managed volume to persist its data.

### 4. Apply Database Migrations

Run Alembic migrations inside the backend container:

```bash
docker compose exec backend uv run alembic upgrade head
```

### 5. Verify Running Services

Check the status of your containers:

```bash
docker compose ps
```

View backend logs:

```bash
docker compose logs -f backend
```

View Celery worker logs:

```bash
docker compose logs -f celery_worker
```

View Redis logs:

```bash
docker compose logs -f redis
```

### 6. Access the API

The API will be available at:

```text
http://localhost:8080
```

Interactive API documentation:

```text
http://localhost:8080/docs
```

### 7. Stop the Services

Stop and remove the containers:

```bash
docker compose down
```

This preserves the Redis Docker volume.

To also remove the associated Docker volumes:

```bash
docker compose down -v
```

**Note:** Removing the volumes permanently deletes their stored data.


## Notification Processing

### Notification Creation

When a notification is created:

- The notification is persisted in PostgreSQL.
- Its initial status is set to `PENDING`.
- The application dispatches a Celery task containing the notification ID.
- The API returns without waiting for the email delivery process to finish.

### Background Delivery

The Celery worker:

1. Receives the notification ID.
2. Opens its own database session.
3. Retrieves the notification from PostgreSQL.
4. Updates its status to `PROCESSING`.
5. Invokes the appropriate notification channel.
6. Updates the notification status according to the delivery result.

### Notification Statuses

| Status | Description |
|---|---|
| PENDING | Notification has been created and is awaiting processing. |
| PROCESSING | A worker is currently processing the notification. |
| SENT | Notification has been successfully delivered. |
| FAILED | Notification delivery has failed. |

## Testing

The project uses pytest for automated testing.

Run the complete test suite:

```bash
uv run pytest
```

Run tests with verbose output:

```bash
uv run pytest -v
```

Run a specific test module:

```bash
uv run pytest tests/notifications/
```

The tests cover areas such as:

- Notification creation and validation.
- Database operations.
- Notification service logic.
- Email delivery implementation.
- API endpoint behaviour.
- Background task processing.

## Design Considerations

### Separation of Concerns

The application follows a layered architecture:

- **Routes:** Handle HTTP requests and responses.
- **Schemas:** Validate incoming and outgoing data.
- **Services:** Implement business logic.
- **Repositories:** Handle database operations.
- **Models:** Define database entities.
- **Workers:** Execute background tasks.
- **Channels:** Encapsulate channel-specific delivery logic.

### Database and Background Processing

PostgreSQL remains the source of truth for notification records and delivery statuses.

Redis is used as a message broker rather than as the primary notification database.

Celery workers use independent database sessions instead of sharing sessions with FastAPI requests.

### Extensibility

The channel-based architecture allows additional notification channels to be introduced without putting channel-specific delivery logic inside the main notification management service.

Potential extensions include:

- SMS notifications.
- Push notifications.
- Additional email providers.

## Future Improvements

- Implement a transactional outbox pattern for reliable task publishing.
- Improve idempotency to prevent duplicate notification delivery.
- Add exponential backoff for failed delivery attempts.
- Implement dead-letter handling for repeatedly failing tasks.
- Add task monitoring and observability.
- Add support for additional notification channels.
- Implement rate limiting and delivery throttling.
- Add authentication and authorization for service-to-service communication.

## License

This project is developed for learning and portfolio purposes.