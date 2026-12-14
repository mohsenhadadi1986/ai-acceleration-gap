#!/usr/bin/env sh
# Run Alembic migrations, then start the API.
set -eu

echo "==> Waiting for database..."
python - <<'PY'
import os, sys, time, socket
from urllib.parse import urlparse

url = os.environ.get("DATABASE_URL", "")
if not url or url.startswith("sqlite"):
    print("SQLite (or empty) DATABASE_URL — skip wait")
    sys.exit(0)

# Normalize SQLAlchemy driver URLs for urlparse
normalized = url.replace("postgresql+psycopg2://", "postgresql://", 1)
normalized = normalized.replace("postgresql+psycopg://", "postgresql://", 1)
parsed = urlparse(normalized)
host = parsed.hostname or "db"
port = parsed.port or 5432

deadline = time.time() + 90
while time.time() < deadline:
    try:
        with socket.create_connection((host, port), timeout=2):
            print(f"Database reachable at {host}:{port}")
            sys.exit(0)
    except OSError as exc:
        print(f"  waiting for {host}:{port} ({exc})")
        time.sleep(2)
print(f"ERROR: could not reach {host}:{port} within 90s", file=sys.stderr)
sys.exit(1)
PY

echo "==> Running Alembic migrations..."
alembic upgrade head
echo "==> Migrations complete."

echo "==> Starting API: $*"
exec "$@"
