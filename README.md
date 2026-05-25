# User Authentication & Role-Based Management REST API

Welcome to the **User Authentication & Role-Based Management REST API**! This is a robust, production-ready backend system built with **Django** and **Django REST Framework (DRF)**. It features secure **JWT (JSON Web Token) authentication**, **custom user models** (email-based login), and **Role-Based Access Control (RBAC)** to distinguish between Admin and standard Member actions.

This project is fully documented, equipped with a comprehensive suite of **17 automated unit tests**, and configured to run out-of-the-box using either **PostgreSQL** or a local fallback database.

---

## Key Features

- **Secure JWT Authentication**: Full login and token refresh capabilities powered by `djangorestframework-simplejwt`.
- **Email-Based Login**: Removed the traditional Django username field and set up email as the unique login identifier.
- **Role-Based Access Control (RBAC)**: Distinct permissions for `ADMIN` and `MEMBER` roles:
  - **Members** can register and manage their own profiles.
  - **Admins** have full CRUD capabilities over all system users.
- **Interactive API Documentation**: Beautiful, live interactive Swagger and Redoc API documentation generated automatically by `drf-spectacular`.
- **Secrets & Environment Management**: Clean separation of secrets using `django-environ` reading from a `.env` file.
- **⚡ Database Flexibility**: Native support for **PostgreSQL** in production with a automatic local SQLite fallback for testing and development.

---

## Project Structure

This project follows the clean **nested apps architecture** to prevent root directory clutter:

```
demo_django_project/
│
├── .venv/                     # Python Virtual Environment
├── config/                    # Main Django project configuration
│   ├── settings.py            # Main settings module (handles .env, JWT, Swagger)
│   ├── urls.py                # Core URL routing (Admin site, APIs, Swagger views)
│   └── ...
├── apps/                      # Nested application module
│   └── users/                 # Custom authentication & role management app
│       ├── models.py          # Custom User model (role choices, email key)
│       ├── managers.py        # Custom UserManager for email authentication
│       ├── permissions.py     # Custom RBAC permission classes
│       ├── serializers.py     # DRF Serializers (Registration, Profile, Admin)
│       ├── views.py           # Generic views & ViewSets
│       ├── urls.py            # App-level routing definitions
│       └── tests/             # Comprehensive unit test suite
│
├── .env                       # Active environment configurations (gitignored)
├── .env.example               # Template environment configurations
├── requirements.txt           # Pinned project dependencies
└── manage.py                  # Django administrative command-line utility
```

---

## Installation & Setup

Follow these simple steps to get your local development environment up and running:

### 1️⃣ Clone the Repository

```bash
git clone <repository-url>
cd demo_django_project
```

### 2️⃣ Create and Activate Virtual Environment

```bash
# Create the virtual environment
python -m venv .venv

# Activate it (Windows PowerShell)
.venv\Scripts\Activate.ps1

# Activate it (macOS/Linux)
source .venv/bin/activate
```

### 3️⃣ Install Project Dependencies

```bash
pip install -r requirements.txt
```

### 4️⃣ Configure Environment Variables

Copy the template `.env.example` file to create your active `.env` file:

```bash
cp .env.example .env
```

Open the `.env` file and configure your settings. Out of the box, it contains a pre-defined secret key and database credentials:

```ini
DEBUG=True
SECRET_KEY=your-django-secret-key-here
# Update the DATABASE_URL below if you want to connect to PostgreSQL:
DATABASE_URL=postgres://postgres:postgres@localhost:5432/demo_django_db
```

_(If no `DATABASE_URL` is set, the project will automatically fall back to local SQLite)._

### 5️⃣ Run Database Migrations

```bash
python manage.py migrate
```

### 6️⃣ Create your First Admin User

Run Django's built-in command. Our custom manager will automatically assign them the `ADMIN` role:

```bash
python manage.py createsuperuser
```

### 7️⃣ Start the Development Server

```bash
python manage.py runserver
```

You can now access the local server at: **`http://127.0.0.1:8000/`**

---

## Core API Endpoints

Below is a summary of the core API endpoints implemented in this project:

### Public Authentication & Signup

- `POST /api/auth/register/` - Register a new standard user (`MEMBER` role).
- `POST /api/auth/token/` - Obtain a JWT token pair (login using `email` and `password`).
- `POST /api/auth/token/refresh/` - Refresh an expired access token using a refresh token.

### Authenticated User Profile

- `GET /api/users/me/` - Retrieve the logged-in user's profile details.
- `PUT /api/users/me/` - Fully update the logged-in user's profile.
- `PATCH /api/users/me/` - Partially update the logged-in user's profile (role and email are locked).

### Administrative User Management (Admin Only)

- `GET /api/admin/users/` - List all users (with support for search, filtering, and pagination).
- `POST /api/admin/users/` - Create a new user with any role (`ADMIN` or `MEMBER`).
- `GET /api/admin/users/<id>/` - Retrieve details of any specific user.
- `PUT /api/admin/users/<id>/` - Fully update any user's profile.
- `PATCH /api/admin/users/<id>/` - Partially update any user's profile (including changing roles).
- `DELETE /api/admin/users/<id>/` - Delete a user.

---

## Running Automated Unit Tests

A comprehensive suite of **17 automated unit tests** validates all aspects of security, authentication, and role permissions. To run the tests, run:

```bash
python manage.py test apps.users
```

---

## License

Distributed under the MIT License. See `LICENSE` for more information.
