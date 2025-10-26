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
- Database Setup (Neon or Local PostgreSQL)
- Running the Project
- API Docs
- Production Deployment (Checklist)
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
- PostgreSQL (Neon recommended or local)
- JWT auth (djangorestframework-simplejwt)
- drf-spectacular (OpenAPI 3)
- Optional media storage via Cloudinary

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
│  ├─ units/                    # Uses CloudinaryField for images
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
- Fill in values for SECRET_KEY, DATABASE_URL, etc.

```cmd
copy .env.example .env
```

5) Initialize the database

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

- API base: BaseUrl/api/ for all endpoints but dashboard under `baseurl/dashboard/` and auth under `baseurl/auth/`
- Admin: BaseUrl/admin/
- Swagger: BaseUrl/
- ReDoc: BaseUrl/api/redoc/

## Environment Variables
Use the provided `.env.example` as a reference. Copy to `.env` and adjust.

Required
- SECRET_KEY: Strong random string (generate below)
- DEBUG: True in development; False in production
- DATABASE_URL: PostgreSQL connection string (Neon or local)

Media/Images (required to upload images)
- CLOUDINARY_URL: cloudinary://<api_key>:<api_secret>@<cloud_name>


Generate a strong SECRET_KEY
```cmd
python -c "from django.core.management.utils import get_random_secret_key as g; print(g())"
```

## Database Setup (Neon or Local PostgreSQL)
Option A: Neon PostgreSQL (recommended for cloud)
1. Create a project/db at https://neon.tech/
2. Copy the connection string like:
   postgresql://username:password@ep-xxx-xxx.region.aws.neon.tech/database_name?sslmode=require
3. Put this into `DATABASE_URL` in `.env`.

Option B: Local PostgreSQL
Use a local DB connection string, e.g.:
```
postgresql://postgres:your_password@localhost:5432/crm_real_state
```
Make sure the database exists and your user/password are correct.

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

and dashboard under `/dashboard/`

and auth under `/auth/`
## API Docs
- Swagger UI: http://127.0.0.1:8000/
- ReDoc: http://127.0.0.1:8000/api/redoc/
- Postman: https://documenter.getpostman.com/view/37742819/2sB3Wjz3tt

## Production Deployment (Checklist)
Use this as a high-level guide. Your hosting platform may vary (Render, Railway, Fly.io, Docker, VPS with Nginx + Gunicorn, etc.).

Configuration
- DEBUG=False
- SECRET_KEY: set to a strong secret
- ALLOWED_HOSTS: set to your domain(s)
- DATABASE_URL: production Postgres (Neon or managed Postgres)
- CLOUDINARY_URL: set if you use image uploads (recommended for production)
- Set environment variables via your hosting provider’s dashboard

Static and Media
- Run: `python manage.py collectstatic` (serve via your platform/Nginx; this project does not bundle WhiteNoise by default)
- Media uploads (unit images) use Cloudinary if CLOUDINARY_URL is configured

App Server
- Common pattern: Nginx (reverse proxy) -> Gunicorn (WSGI) -> Django
- Example process command (on Linux):
  gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 3

Security
- Restrict CORS for production; do not leave CORS_ALLOW_ALL_ORIGINS=True in production
- Consider setting Django security headers (SECURE_SSL_REDIRECT, SESSION_COOKIE_SECURE, CSRF_COOKIE_SECURE) at the platform level or in settings if needed

Migrations and Admin
- On each deploy: `python manage.py migrate`
- Create at least one admin user

Health/Smoke test
- Check `/` (Swagger), `/admin/`, and a simple `/api/cities/` request after deploy

## Troubleshooting
- Database connection errors: verify `DATABASE_URL` and that the DB allows connections (Neon often requires sslmode=require)
- ImportError: cloudinary: install the Cloudinary package if using image uploads
  - `pip install cloudinary`
---
All rights reserved © @bassanthossamxx
