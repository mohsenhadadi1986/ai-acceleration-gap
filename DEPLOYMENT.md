# Deployment

## Local first (your PC)

Primary path — works on Windows, macOS, and Linux with Docker Desktop / Docker Engine:

```bash
cp .env.example .env          # optional; defaults already work
docker compose up --build
```

Then open:

| Service | URL |
|---------|-----|
| Frontend | http://localhost:3000 |
| API docs | http://localhost:8000/docs |
| Health | http://localhost:8000/api/v1/health |

On start, the backend **runs Alembic migrations** and **seeds paper example scenarios**.

Local compose reaches Postgres through `host.docker.internal` (published host port) so the stack works even when container-bridge TCP is restricted; production compose uses the internal `db` hostname.

Hot reload while developing:

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build
```

- Frontend HMR: http://localhost:5173  
- API: http://localhost:8000  

## Later: VPS on Hetzner behind ai-eos.it

1. Point DNS (subdomain or keep apex) at the server.
2. Install Docker + Compose on the VPS.
3. Clone this repo; copy `.env.example` → `.env` and set strong `POSTGRES_PASSWORD`.
4. For a **subpath** such as `https://ai-eos.it/acceleration-gap/`:

```env
ENVIRONMENT=production
POSTGRES_PASSWORD=…strong…
CORS_ORIGINS=https://ai-eos.it,https://www.ai-eos.it
ROOT_PATH=/acceleration-gap
VITE_BASE_PATH=/acceleration-gap/
VITE_API_BASE_URL=/acceleration-gap/api/v1
FRONTEND_PORT=8080
```

5. Start production stack:

```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml up --build -d
```

6. Put a host reverse proxy (Caddy or nginx) in front with HTTPS, for example Caddy:

```caddy
ai-eos.it {
  handle_path /acceleration-gap/* {
    reverse_proxy localhost:8080
  }
}
```

Or nginx: terminate TLS, `proxy_pass` to `127.0.0.1:8080`, and preserve the `/acceleration-gap/` prefix (the frontend is built with that `VITE_BASE_PATH`; the container nginx also proxies `/acceleration-gap/api/` to FastAPI).

### Subdomain alternative

Build with `VITE_BASE_PATH=/` and `VITE_API_BASE_URL=/api/v1`, publish frontend on `acceleration-gap.ai-eos.it`, and proxy `/api/` to the backend container.

## Checklist

- [ ] `.env` secrets not committed
- [ ] Postgres not published to the public internet (`docker-compose.prod.yml` clears `db` ports)
- [ ] HTTPS certificates valid
- [ ] `CORS_ORIGINS` matches the real site origin
- [ ] `/api/v1/health` returns `ok` through the public URL
