FROM python:3.11-slim

WORKDIR /app

# Install system dependencies required for mysqlclient
RUN apt-get update && apt-get install -y --no-install-recommends \
    default-libmysqlclient-dev \
    build-essential \
    pkg-config \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Collect static files
RUN python manage.py collectstatic --noinput || true

# Create entrypoint script with MySQL wait logic
RUN echo '#!/bin/bash\n\
set -e\n\
\n\
echo "=== Glam Pro Backend Starting ==="\n\
\n\
# Wait for MySQL to be ready\n\
echo "Waiting for MySQL at $DB_HOST:$DB_PORT..."\n\
for i in {1..30}; do\n\
    if python -c "import MySQLdb; MySQLdb.connect(host=\"$DB_HOST\", port=int(\"$DB_PORT\"), user=\"$DB_USER\", passwd=\"$DB_PASSWORD\", db=\"$DB_NAME\")" 2>/dev/null; then\n\
        echo "✓ MySQL is ready!"\n\
        break\n\
    fi\n\
    echo "Attempt $i/30: MySQL not ready yet, waiting..."\n\
    sleep 2\n\
done\n\
\n\
# Run migrations\n\
echo "Running database migrations..."\n\
python manage.py makemigrations --noinput || true\n\
python manage.py migrate --noinput\n\
echo "✓ Migrations complete"\n\
\n\
# Create superuser if not exists\n\
echo "Checking for superuser..."\n\
python manage.py shell -c "\n\
from django.contrib.auth import get_user_model;\n\
import os;\n\
User = get_user_model();\n\
username = os.environ.get(\"DJANGO_SUPERUSER_USERNAME\", \"admin\");\n\
email = os.environ.get(\"DJANGO_SUPERUSER_EMAIL\", \"admin@example.com\");\n\
password = os.environ.get(\"DJANGO_SUPERUSER_PASSWORD\", \"changeme\");\n\
if not User.objects.filter(username=username).exists():\n\
    User.objects.create_superuser(username, email, password);\n\
    print(f\"✓ Superuser created: {username}\");\n\
else:\n\
    print(f\"✓ Superuser {username} already exists\");\n\
"\n\
\n\
# Load initial data if exists\n\
if [ -f "/app/fixtures/initial_data.json" ]; then\n\
    echo "Loading initial data..."\n\
    python manage.py loaddata /app/fixtures/initial_data.json || echo "⚠ Fixtures already loaded or error occurred"\n\
    echo "✓ Fixtures processed"\n\
fi\n\
\n\
echo "=== Glam Pro Backend Ready ==="\n\
echo "Admin URL: http://localhost:8001/admin/"\n\
echo "Config API: http://localhost:8001/api/config/concerns/"\n\
\n\
# Start server\n\
exec gunicorn backend.wsgi:application --bind 0.0.0.0:8001 --workers 2 --timeout 120\n\
' > /app/entrypoint.sh && chmod +x /app/entrypoint.sh

EXPOSE 8001

CMD ["/app/entrypoint.sh"]
