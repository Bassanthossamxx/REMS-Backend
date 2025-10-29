#!/usr/bin/env bash

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# ---------- Configuration----------
: "${PA_USER:=crm}"                                   # Your PythonAnywhere username
: "${APP_NAME:=crm}"                                  # App name / Virtualenv name
: "${PROJECT_DIR:=${SCRIPT_DIR}}"                     # Django project directory (defaults to this script's dir)
: "${VENV_DIR:=/home/${PA_USER}/.virtualenvs/${APP_NAME}}"  # Path to your virtualenv
: "${ADMIN_EMAIL:=admin@crmrealstate.com}"            # Admin email
: "${ADMIN_PASSWORD:=135684}"                         # Admin password (change later)
: "${DOMAIN:=${PA_USER}.pythonanywhere.com}"          # PythonAnywhere domain

VENV_PYTHON="${VENV_DIR}/bin/python"
VENV_PIP="${VENV_DIR}/bin/pip"

# ---------- Helpers ----------
ensure_env_kv() {
  # ensure_env_kv KEY VALUE
  local key="$1"; shift
  local value="$1"; shift
  if ! grep -E -q "^${key}=" .env; then
    echo "${key}=${value}" >> .env
    echo "   • Added ${key} to .env"
  fi
}

# ---------- Info ----------
echo ""
echo " Deploying Django app on PythonAnywhere"
echo "--------------------------------------------"
echo "User:            ${PA_USER}"
echo "App Name:        ${APP_NAME}"
echo "Project Dir:     ${PROJECT_DIR}"
echo "Virtualenv Dir:  ${VENV_DIR}"
echo "Admin Email:     ${ADMIN_EMAIL}"
echo "Domain:          ${DOMAIN}"
echo "--------------------------------------------"

# ---------- Validations ----------
if [ ! -d "${PROJECT_DIR}" ]; then
  echo "Project directory not found: ${PROJECT_DIR}" >&2
  exit 1
fi

if [ ! -x "${VENV_PYTHON}" ]; then
  echo " Virtualenv not found: ${VENV_DIR}" >&2
  echo " Create it first: mkvirtualenv -p python3.10 ${APP_NAME}" >&2
  exit 1
fi

# ---------- Deployment Steps ----------
cd "${PROJECT_DIR}"

# Ensure .env exists with required keys before running Django commands
if [ ! -f .env ]; then
  echo " Creating .env (not found)..."
  SECRET_KEY_GEN="$(${VENV_PYTHON} - <<'PY'
import secrets
print(secrets.token_urlsafe(64))
PY
)"
  cat > .env <<EOF
SECRET_KEY=${SECRET_KEY_GEN}
DEBUG=False
ALLOWED_HOSTS=*
CSRF_TRUSTED_ORIGINS=*
EOF
  echo " .env created with SECRET_KEY, DEBUG, ALLOWED_HOSTS='*', CSRF_TRUSTED_ORIGINS='*'"
else
  echo "Using existing .env"
  # Backfill required keys if missing
  SECRET_KEY_GEN="$(${VENV_PYTHON} - <<'PY'
import secrets
print(secrets.token_urlsafe(64))
PY
)"
  ensure_env_kv SECRET_KEY "${SECRET_KEY_GEN}"
  ensure_env_kv DEBUG False
  ensure_env_kv ALLOWED_HOSTS "*"
  ensure_env_kv CSRF_TRUSTED_ORIGINS "*"
fi

echo " Installing dependencies..."
"${VENV_PIP}" install -r requirements.txt

echo " Running Django deploy checks..."
"${VENV_PYTHON}" manage.py check --deploy || true

echo " Running database migrations..."
"${VENV_PYTHON}" manage.py migrate --noinput

echo " Creating superuser (if needed)..."
"${VENV_PYTHON}" manage.py shell -c "
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(email='${ADMIN_EMAIL}').exists():
    User.objects.create_superuser(email='${ADMIN_EMAIL}', password='${ADMIN_PASSWORD}')
    print(' Superuser created: ${ADMIN_EMAIL} / ${ADMIN_PASSWORD}')
else:
    print(' Superuser already exists: ${ADMIN_EMAIL}')
"

echo " Collecting static files..."
"${VENV_PYTHON}" manage.py collectstatic --noinput

echo ""
echo " Deployment completed successfully!"
echo " Visit your app at: https://${DOMAIN}"
