# EventHub API – Event Registration & Management System

> **CodeAlpha Backend Development Internship – Task 2**  
> A production-grade RESTful API built with **Django**, **Django REST Framework (DRF)**, **JWT Authentication**, and **PostgreSQL / SQLite**. Includes capacity limits, duplicate registration prevention, QR code ticket generation, OpenAPI / Swagger documentation, Docker support, and test suite.

---

## 🌟 Key Features

- **🔐 Custom JWT Authentication & Roles**: Support for `ATTENDEE`, `ORGANIZER`, and `ADMIN` user roles using `djangorestframework-simplejwt`.
- **📅 Full Event Lifecycle Management**: Create, update, delete, and list events with search (`title`, `description`, `location`), category filtering, date ranges, and pagination.
- **🎟️ Smart Registration Engine**:
  - **Concurrency Safety**: Database row-level locks (`select_for_update()`) to prevent overselling beyond event capacity.
  - **Duplicate Prevention**: Database constraints and validation logic prevent multiple active registrations by the same user.
  - **Deadline Enforcement**: Restricts registration if event capacity is full, event start time has passed, or registration deadline has expired.
  - **Registration Cancellation**: Freeing up seats automatically when a registration is cancelled.
- **📱 QR Code Ticket Generation**: Auto-generated base64 PNG QR code ticket containing ticket UUID and check-in payload.
- **✉️ Email Notifications**: Console email backend sending formatted ticket confirmation emails to attendees upon registration.
- **📚 Interactive OpenAPI / Swagger Docs**: Complete interactive API playground served at `/api/v1/docs/` using `drf-spectacular`.
- **🐳 Containerized Production Setup**: Multi-container Docker configuration with `Dockerfile` and `docker-compose.yml` for PostgreSQL integration.
- **🧪 100% Passing Test Suite**: 11 automated unit/API tests covering authentication, event rules, capacity limits, and ticket workflows.

---

## 🏗️ Project Architecture & App Structure

```
eventhub_api/
├── manage.py                       # Django CLI tool
├── requirements.txt                # Python dependencies
├── Dockerfile                      # Production Docker build container
├── docker-compose.yml              # Local multi-container setup (PostgreSQL + Web)
├── .env / env.example              # Environment variables configuration
├── EventHub_API.postman_collection.json # Exported Postman collection
├── eventhub/                       # Main settings & configuration
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── apps/
│   ├── users/                      # User authentication & CustomUser model
│   ├── events/                     # Event CRUD, category management, filters
│   └── registrations/              # Registration business logic, QR generator & tickets
└── common/                         # Custom permissions & exception formatting
```

---

## 🚀 Quick Start Guide (Direct Run)

### 1. Prerequisites
- Python 3.10+
- `pip`

### 2. Setup & Installation

```bash
# Move into project directory
cd eventhub_api

# Install dependencies
pip install -r requirements.txt

# Run Database Migrations
python manage.py migrate

# Seed Demo Data (Admin, Organizer, Categories, Events)
python manage.py seed_data

# Start Development Server
python manage.py runserver 0.0.0.0:8000
```

The API will now be live at **`http://127.0.0.1:8000/api/v1/`**!

---

## 🔑 Pre-Seeded Demo Credentials

Running `python manage.py seed_data` populates the database with demo accounts:

| Role | Username | Password | Email | Purpose |
|---|---|---|---|---|
| **Admin** | `admin` | `admin123` | `admin@eventhub.com` | Full system access & Django Admin panel |
| **Organizer** | `organizer_alex` | `password123` | `alex@eventhub.com` | Event creation & attendee tracking |
| **Attendee 1** | `john_doe` | `password123` | `john@example.com` | Event registration & ticket retrieval |
| **Attendee 2** | `jane_smith` | `password123` | `jane@example.com` | Event registration & capacity testing |

---

## 📖 Interactive API Documentation

- **Swagger UI**: [http://127.0.0.1:8000/api/v1/docs/](http://127.0.0.1:8000/api/v1/docs/)
- **ReDoc UI**: [http://127.0.0.1:8000/api/v1/redoc/](http://127.0.0.1:8000/api/v1/redoc/)
- **Raw OpenAPI 3.0 Schema**: `http://127.0.0.1:8000/api/v1/schema/`
- **Django Admin Panel**: [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)

---

## 🌐 API Endpoint Reference

### 🔐 Authentication (`/api/v1/auth/`)

| Method | Endpoint | Description | Auth Required |
|---|---|---|---|
| `POST` | `/api/v1/auth/register/` | Register new user account | No |
| `POST` | `/api/v1/auth/login/` | Obtain Access & Refresh JWT tokens | No |
| `POST` | `/api/v1/auth/token/refresh/` | Refresh JWT access token | No |
| `GET/PUT`| `/api/v1/auth/profile/` | Retrieve or update user profile | Bearer Token |

### 📅 Event Lifecycle (`/api/v1/events/`)

| Method | Endpoint | Description | Auth Required |
|---|---|---|---|
| `GET` | `/api/v1/events/` | List events (search, filter, paginate) | No |
| `POST` | `/api/v1/events/` | Create new event | Organizer / Admin |
| `GET` | `/api/v1/events/{id}/` | Get detailed event view | No |
| `PUT/DEL`| `/api/v1/events/{id}/` | Update or delete event | Event Organizer / Admin |
| `GET` | `/api/v1/categories/` | List or create categories | No (Write: Auth) |

### 🎟️ Registrations & Tickets (`/api/v1/registrations/`)

| Method | Endpoint | Description | Auth Required |
|---|---|---|---|
| `POST` | `/api/v1/events/{id}/register/` | Register for an event | Authenticated |
| `GET` | `/api/v1/registrations/my/` | View user's event tickets | Authenticated |
| `GET` | `/api/v1/registrations/{id}/ticket/` | Get QR ticket details | Ticket Holder / Admin |
| `POST` | `/api/v1/registrations/{id}/cancel/` | Cancel event registration | Ticket Holder / Admin |
| `GET` | `/api/v1/events/{id}/attendees/` | View event attendee list | Event Organizer / Admin |

---

## 🐳 Running with Docker & PostgreSQL

To run the full stack (PostgreSQL + Gunicorn Django) via Docker Compose:

```bash
docker-compose up --build
```

Access the service at `http://localhost:8000/api/v1/docs/`.

---

## 🧪 Running Automated Tests

Run the complete test suite across all apps:

```bash
python manage.py test apps.users.tests apps.events.tests apps.registrations.tests
```

### Test Results Output:
```text
Found 11 test(s).
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
...........
----------------------------------------------------------------------
Ran 11 tests in 6.463s

OK
Destroying test database for alias 'default'...
```

---

## 📮 Postman Collection

Import `EventHub_API.postman_collection.json` directly into Postman to test all endpoints. Pre-configured environment variables automatically capture the JWT Bearer Token upon calling the `/auth/login/` request!
