#!/usr/bin/env sh
# Prefer Compose service DNS `db`, fall back to host.docker.internal.
set -eu

echo "==> Resolving database host..."
export DATABASE_URL="$(
python - <<'PY'
import os, socket, time
from urllib.parse import urlparse, urlunparse

url = os.environ.get("DATABASE_URL", "sqlite:///./acceleration_gap.db")
if url.startswith("sqlite"):
    print(url)
    raise SystemExit

def normalize(u: str) -> str:
    return (
        u.replace("postgresql+psycopg2://", "postgresql://", 1)
        .replace("postgresql+psycopg://", "postgresql://", 1)
    )

def reachable(host: str, port: int, timeout: float = 2.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False

parsed = urlparse(normalize(url))
port = parsed.port or 5432
candidates = []
# Prefer explicit host in URL, then classic compose DNS, then host gateway
for host in (parsed.hostname, "db", "host.docker.internal"):
    if host and host not in candidates:
        candidates.append(host)

chosen = None
for host in candidates:
    deadline = time.time() + 45
    while time.time() < deadline:
        if reachable(host, port):
            chosen = host
            break
        time.sleep(1)
    if chosen:
        break

if not chosen:
    raise SystemExit("ERROR: no database host reachable among: " + ", ".join(candidates))

# Rewrite URL host
userinfo = ""
if parsed.username:
    userinfo = parsed.username
    if parsed.password:
        userinfo += f":{parsed.password}"
    userinfo += "@"
new_netloc = f"{userinfo}{chosen}:{port}"
# Preserve original driver prefix
prefix = "postgresql+psycopg2://"
if url.startswith("postgresql+psycopg://"):
    prefix = "postgresql+psycopg://"
elif url.startswith("postgresql://"):
    prefix = "postgresql://"
path = parsed.path or "/"
query = f"?{parsed.query}" if parsed.query else ""
print(f"{prefix}{new_netloc}{path}{query}")
print(f"Using database host: {chosen}", file=__import__("sys").stderr)
PY
)"

echo "==> Running Alembic migrations..."
alembic upgrade head
echo "==> Migrations complete."

echo "==> Starting API: $*"
exec "$@"
