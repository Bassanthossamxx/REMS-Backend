# Real Estate Management System Server

A Django REST Framework-based backend API for managing real estate properties, owners, tenants, rentals, inventory, and notifications. This CRM provides comprehensive property management capabilities with RESTful endpoints and OpenAPI docs.

Postman collection: https://documenter.getpostman.com/view/37742819/2sB3Wjz3tt

Frontend: https://crmbild.netlify.app/

## Table of Contents
- Features
- Tech Stack
- Project Structure
- Quick Start (Development)
- Environment Variables
- Database
- Running the Project
- API Docs
- Deploy to PythonAnywhere (Step-by-step)
- Production Deployment (General)
- Troubleshooting

## Features
- Property management: units with details, images, and status tracking
- Owner management: owners and associated units
- Tenant management: info, ratings, notes
- Rents and payments: tracking with methods and statuses
- Inventory: per-unit assets and equipment
- Notifications: automated events
- API documentation: Swagger UI and ReDoc via drf-spectacular

## Tech Stack
- Django 5.2.x
- Django REST Framework 3.14.x
- SQLite by default (simple/local and PythonAnywhere free tier)
- Optional PostgreSQL (see notes)
- JWT auth (djangorestframework-simplejwt)
- drf-spectacular (OpenAPI 3)

## Project Structure
```
CRM-Real-State-Server/
├─ config/                      # Project configuration
│  ├─ __init__.py
│  ├─ settings.py               # Main settings file
│  ├─ urls.py                   # Root URL configuration
│  ├─ choices.py                # Cross-app choices/enums
│  ├─ validation.py             # Shared validators
│  ├─ wsgi.py                   # WSGI
│  └─ asgi.py                   # ASGI
│
├─ apps/
│  ├─ core/                     # Auth, cities, districts, JWT endpoints
│  ├─ owners/
│  ├─ tenants/
│  ├─ units/                    # Uses ImageField for media (stored under MEDIA_ROOT)
│  ├─ rents/
│  ├─ inventory/
│  ├─ notifications/
│  └─ payments/
│
├─ docs/                        # API docs and ERD
├─ manage.py
├─ requirements.txt
├─ .env.example                 # Sample env file (copy to .env)
└─ README.md
```

## Quick Start (Development)
1) Clone and enter the project

```cmd
git clone <repository-url>
cd CRM-Real-State-Server
```

2) Create and activate a virtual environment (Windows)

```cmd
python -m venv .venv
.venv\Scripts\activate
```

3) Install dependencies

```cmd
pip install -r requirements.txt
```

4) Configure environment variables
- Copy `.env.example` to `.env`
- Fill in SECRET_KEY and adjust DEBUG/hosts as needed

```cmd
copy .env.example .env
```

5) Initialize the database (SQLite by default)

```cmd
python manage.py makemigrations
python manage.py migrate
```

6) Create a superuser (for admin and initial login)

```cmd
python manage.py createsuperuser
```

7) Run the server

```cmd
python manage.py runserver
```

- API base: BaseUrl/api/ for app endpoints, dashboard under `BaseUrl/dashboard/`, and auth under `BaseUrl/auth/`
- Admin: BaseUrl/admin/
- Swagger: BaseUrl/
- ReDoc: BaseUrl/api/redoc/

## Environment Variables
Use the provided `.env.example` as a reference. Copy to `.env` and adjust.

Required
- SECRET_KEY: Strong random string (generate below)
- DEBUG: True in development; False in production
- ALLOWED_HOSTS: Comma-separated list. For local dev you can leave `*` or `127.0.0.1,localhost`. For PythonAnywhere set to `yourusername.pythonanywhere.com`.
- CSRF_TRUSTED_ORIGINS: Comma-separated origins, e.g. `https://yourusername.pythonanywhere.com`

Optional
- DATABASE_URL: If you switch from SQLite to Postgres/MySQL (note: default settings.py uses SQLite and does not parse DATABASE_URL; use only if you modify settings to support it)
- CLOUDINARY_URL: Only if you later integrate Cloudinary. Current code stores images locally under `MEDIA_ROOT`.

Generate a strong SECRET_KEY
```cmd
python -c "from django.core.management.utils import get_random_secret_key as g; print(g())"
```

## Database
- Default is SQLite (file `db.sqlite3` in the project root). This is supported on PythonAnywhere free tier and for local development.
- If you want PostgreSQL, you can adapt `config/settings.py` to use `dj-database-url` or Django `DATABASES` with your credentials. This project ships preconfigured for SQLite to keep deployment simple.

## Running the Project
- Apply migrations: `python manage.py migrate`
- Create superuser: `python manage.py createsuperuser`
- Start dev server: `python manage.py runserver`

Auth endpoints (JWT)
- POST /auth/login/ (superuser login)
- POST /auth/refresh/
- POST /auth/logout/

Core data
- GET /api/cities/
- GET /api/districts/

All business endpoints are under `/api/` (owners, tenants, units, rents, payments, inventory, notifications). See the Swagger UI for full details.

Dashboard endpoints are under `/dashboard/`.

## API Docs
- Swagger UI: http://127.0.0.1:8000/
- ReDoc: http://127.0.0.1:8000/api/redoc/
- Postman: https://documenter.getpostman.com/view/37742819/2sB3Wjz3tt

## Production Deployment (General)
If deploying elsewhere (Render, Railway, VPS):

Configuration
- DEBUG=False
- SECRET_KEY: strong secret
- ALLOWED_HOSTS: your domain(s)
- Set CSRF_TRUSTED_ORIGINS to your HTTPS origins

Static and Media
- Run: `python manage.py collectstatic`
- Serve `/static/` and `/media/` via your platform or Nginx

App Server
- Example: `gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 3`

Security
- Restrict CORS in production (this project allows all origins by default)
- Consider enabling `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`

Migrations and Admin
- On each deploy: `python manage.py migrate`
- Create at least one admin user

## Troubleshooting
- 403 CSRF on PythonAnywhere: Ensure CSRF_TRUSTED_ORIGINS includes `https://<yourusername>.pythonanywhere.com` and your frontend origin if any.
- 400/500 host header errors: Set ALLOWED_HOSTS correctly.
- Static files 404 on PythonAnywhere: Verify `/static/` mapping and that `collectstatic` populated `staticfiles/`.
- Media files 404: Add `/media/` mapping and ensure uploaded files are under the `media/` directory.
- Virtualenv issues (500 errors): Confirm the Web tab points to the correct virtualenv and that `pip install -r requirements.txt` completed without errors.
- Requirements encoding error: If `pip` complains about `requirements.txt` encoding, re-save it as UTF-8 on your machine and re-upload, or install packages individually.

---
All rights reserved © @bassanthossamxx
