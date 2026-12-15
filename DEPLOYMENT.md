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
| PDF | http://localhost:3000/paper/When_AI_Generates_Faster_Than_We_Can_Verify.pdf |

On start, the backend **runs Alembic migrations** and **seeds paper example scenarios**.  
Local compose is **writable** (`ALLOW_SCENARIO_WRITES=true`) so you can save presets.

Hot reload while developing:

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build
```

- Frontend HMR: http://localhost:5173  
- API: http://localhost:8000  

---

## Production on ai-eos.it (`/research/ai-acceleration-gap/`)

### Edge contract (shared with other PRs)

The **edge nginx** container (`edge-nginx` on Docker network `edge`) **strips** the public prefix  
`/research/ai-acceleration-gap/` and proxies to **`gap-frontend:80`**.

So inside this stack:

| Browser asks for | Edge forwards to gap-frontend as |
|------------------|----------------------------------|
| `/research/ai-acceleration-gap/` | `/` |
| `/research/ai-acceleration-gap/api/v1/health` | `/api/v1/health` |
| `/research/ai-acceleration-gap/paper/….pdf` | `/paper/….pdf` |

`gap-frontend` nginx then proxies `/api/` → `gap-backend:8000`.  
Only **`gap-frontend`** joins the external `edge` network. **`gap-backend`** and **`gap-postgres`** stay on a private compose network. **No host ports** are published.

The public app is **read-only**: sliders + charts + load paper presets. Scenario create/update/delete return **403**; the save/delete UI is hidden. CSV upload and the committed fastapi snapshot still work. Live GitHub fetch needs `GITHUB_TOKEN` in production (rate-limited).

### One-time VPS setup

```bash
# 1) Ensure the shared edge network exists (edge-nginx already uses it)
docker network create edge 2>/dev/null || true

# 2) Clone into the agreed path
sudo mkdir -p /opt/apps
sudo git clone https://github.com/mohsenhadadi1986/ai-acceleration-gap.git /opt/apps/ai-acceleration-gap
cd /opt/apps/ai-acceleration-gap

# 3) Secrets
cp .env.example .env
# Edit .env — at minimum set a strong POSTGRES_PASSWORD (required by compose)
nano .env

# 4) First bring-up
docker compose -f docker-compose.prod.yml up -d --build

# 5) Smoke checks (from the VPS; paths as the frontend container sees them)
docker exec gap-frontend wget -qO- http://127.0.0.1/ | head
docker exec gap-frontend wget -qO- http://127.0.0.1/api/v1/health
docker exec gap-frontend wget -qO- http://127.0.0.1/api/v1/config
# Public (after edge is wired):
curl -fsS https://ai-eos.it/research/ai-acceleration-gap/api/v1/health
curl -fsSI https://ai-eos.it/research/ai-acceleration-gap/paper/When_AI_Generates_Faster_Than_We_Can_Verify.pdf
```

Suggested `.env` production values:

```env
ENVIRONMENT=production
POSTGRES_PASSWORD=…strong…
ALLOW_SCENARIO_WRITES=false
READ_ONLY=true
CORS_ORIGINS=https://ai-eos.it,https://www.ai-eos.it
ROOT_PATH=/research/ai-acceleration-gap
VITE_BASE_PATH=/research/ai-acceleration-gap/
VITE_API_BASE_URL=/research/ai-acceleration-gap/api/v1
# GITHUB_TOKEN=…   # optional for live PR fetch
```

### GitHub Actions deploy

On push to `main`, `.github/workflows/deploy.yml` SSHs to the VPS and runs:

```bash
cd /opt/apps/ai-acceleration-gap
git pull --ff-only
docker compose -f docker-compose.prod.yml up -d --build
```

Required repository secrets: `VPS_HOST`, `VPS_USER`, `VPS_SSH_KEY`, `VPS_KNOWN_HOSTS`.

**If VPS RAM is tight:** prefer building images in GitHub Actions and pushing to GHCR, then on the VPS only `docker compose pull && up -d` (no local `npm`/`pip` build). That path is not required for the default workflow but is the recommended fallback when `docker compose … --build` OOMs.

### Optional local prod-compose smoke (prefix strip)

When you cannot talk to the real edge yet, or Docker ICC is flaky on a CI/agent VM:

```bash
docker network create edge 2>/dev/null || true
cp .env.example .env   # set POSTGRES_PASSWORD
docker compose -f docker-compose.prod.yml -f docker-compose.prod.verify.yml \
  --env-file .env up -d --build
curl -fsS http://127.0.0.1:18080/research/ai-acceleration-gap/api/v1/health
curl -fsSI http://127.0.0.1:18080/research/ai-acceleration-gap/paper/When_AI_Generates_Faster_Than_We_Can_Verify.pdf
```

`docker-compose.prod.verify.yml` is **not** for the VPS. It publishes loopback helper ports and a host-network edge stub that strips `/research/ai-acceleration-gap/` the same way production edge does.

### Checklist

- [ ] `.env` secrets not committed; `POSTGRES_PASSWORD` set
- [ ] Docker network `edge` exists; only `gap-frontend` attached
- [ ] No host ports published by this stack
- [ ] Edge strip + proxy configured for `/research/ai-acceleration-gap/`
- [ ] `https://ai-eos.it/research/ai-acceleration-gap/api/v1/health` → `ok`
- [ ] `https://ai-eos.it/research/ai-acceleration-gap/paper/When_AI_Generates_Faster_Than_We_Can_Verify.pdf` serves the PDF
- [ ] `/api/v1/config` reports `read_only: true` / `allow_scenario_writes: false`
- [ ] Scenario POST returns 403 on production
