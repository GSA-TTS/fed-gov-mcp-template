# Remote Deployment Guide

This guide covers deploying the MCP server as a persistent HTTP endpoint using the `streamable-http` transport. This is needed when you want to:

- Share the server with a team without everyone running it locally
- Connect to it from claude.ai (which requires a remote URL)
- Run it as a managed service with uptime monitoring

The `Dockerfile` at the repo root handles the build. All options below assume you have Docker available locally for building/testing.

---

## Test Locally First

Before deploying to a cloud provider, verify the HTTP server works on your machine:

```bash
# Start the server in HTTP mode
MCP_TRANSPORT=streamable-http uv run python main.py
```

The server listens on `http://localhost:8000`. You can point Claude Code at it with:

```json
{
  "mcpServers": {
    "fed-gov-mcp-local-http": {
      "type": "http",
      "url": "http://localhost:8000/mcp"
    }
  }
}
```

---

## Option 1 — Railway (Recommended for Simplicity)

Railway detects the `Dockerfile` automatically and handles builds, deploys, and TLS.

**Steps:**

1. Push this repo to GitHub.
2. Go to [railway.app](https://railway.app) → New Project → Deploy from GitHub repo.
3. Select your repo. Railway will detect the `Dockerfile`.
4. Add environment variables under **Variables**:
   ```
   MCP_TRANSPORT=streamable-http
   MCP_HOST=0.0.0.0
   MCP_PORT=8000
   # Add your dataset API keys here
   ```
5. Railway assigns a public HTTPS URL (e.g. `https://fed-gov-mcp-production.up.railway.app`).
6. Connect Claude to it:
   ```json
   {
     "mcpServers": {
       "fed-gov-mcp": {
         "type": "http",
         "url": "https://your-app.up.railway.app/mcp"
       }
     }
   }
   ```

**Notes:**
- The free tier sleeps after inactivity; upgrade to a paid plan for always-on.
- Railway auto-redeploys on every push to your main branch.

---

## Option 2 — Fly.io

Good for low-latency global deployments.

**Prerequisites:** [Install flyctl](https://fly.io/docs/hands-on/install-flyctl/) and log in.

**Steps:**

```bash
# From the repo root
fly launch --no-deploy    # creates fly.toml, detects Dockerfile

# Edit fly.toml to set the internal port:
# [http_service]
#   internal_port = 8000

# Set secrets (env vars)
fly secrets set MCP_TRANSPORT=streamable-http
fly secrets set EXAMPLE_API_KEY=your_key_here

# Deploy
fly deploy
```

Your app will be available at `https://your-app-name.fly.dev`.

Connect Claude:
```json
{
  "mcpServers": {
    "fed-gov-mcp": {
      "type": "http",
      "url": "https://your-app-name.fly.dev/mcp"
    }
  }
}
```

---

## Option 3 — Google Cloud Run

Good for pay-per-request workloads (no cost when idle).

**Prerequisites:** [gcloud CLI](https://cloud.google.com/sdk/docs/install) installed and authenticated.

```bash
PROJECT_ID=your-gcp-project-id
IMAGE=gcr.io/$PROJECT_ID/fed-gov-mcp

# Build and push
docker build -t $IMAGE .
docker push $IMAGE

# Deploy
gcloud run deploy fed-gov-mcp \
  --image $IMAGE \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --port 8000 \
  --set-env-vars MCP_TRANSPORT=streamable-http,MCP_HOST=0.0.0.0,MCP_PORT=8000
```

Cloud Run assigns a `*.run.app` URL. Pass it to Claude as above.

**Note on `--allow-unauthenticated`:** This makes the endpoint publicly reachable. For production, remove this flag and use Cloud Run's IAM-based auth or add your own API key middleware.

---

## Option 4 — cloud.gov (Recommended for Federal Agencies)

cloud.gov is a FedRAMP-authorized PaaS built on Cloud Foundry, operated by GSA. It is the lowest-friction path to a compliant deployment for federal government workloads.

**Prerequisites:**
- A cloud.gov account ([request sandbox access](https://cloud.gov/sign-up/))
- [Cloud Foundry CLI (`cf`)](https://docs.cloudfoundry.org/cf-cli/install-go-cli.html) installed
- Docker CLI and a Docker Hub account (or another registry accessible from cloud.gov)

**Steps:**

1. **Build and push the Docker image** to a registry:
   ```bash
   docker build -t yourdockerusername/fed-gov-mcp:latest .
   docker push yourdockerusername/fed-gov-mcp:latest
   ```

2. **Log in to cloud.gov:**
   ```bash
   cf login -a api.fr.cloud.gov --sso
   ```
   Follow the browser prompt to authenticate with your agency credentials.

3. **Target your org and space:**
   ```bash
   cf target -o your-org -s your-space
   ```

4. **Create a `manifest.yml`** in the repo root for repeatable deploys. Cloud Foundry injects `PORT=8080` into the container; set `MCP_PORT` to match:
   ```yaml
   ---
   applications:
     - name: fed-gov-mcp
       docker:
         image: yourdockerusername/fed-gov-mcp:latest
         username: yourdockerusername
       instances: 1
       memory: 512M
       env:
         MCP_TRANSPORT: streamable-http
         MCP_HOST: "0.0.0.0"
         MCP_PORT: "8080"
       routes:
         - route: fed-gov-mcp.app.cloud.gov
       health-check-type: http
       health-check-http-endpoint: /health
   ```

5. **Deploy:**
   ```bash
   cf push
   ```

6. **Set secrets** via `cf set-env` — do not put API keys in `manifest.yml`:
   ```bash
   cf set-env fed-gov-mcp EXAMPLE_API_KEY your_key_here
   cf restage fed-gov-mcp
   ```

7. **Connect Claude:**
   ```json
   {
     "mcpServers": {
       "fed-gov-mcp": {
         "type": "http",
         "url": "https://fed-gov-mcp.app.cloud.gov/mcp"
       }
     }
   }
   ```

**Notes:**
- **PORT vs MCP_PORT:** Cloud Foundry injects `PORT=8080` into the container at runtime. Setting `MCP_PORT=8080` in `manifest.yml` keeps our config in sync with what CF expects.
- **Health check:** The `/health` endpoint registered in `routes.py` is used as the CF health check target. Without it, CF will fail to start the app in HTTP health-check mode.
- **Secrets:** `cf set-env` stores values in CF's encrypted environment store. Do not commit API keys in `manifest.yml` — add `manifest.yml` to `.gitignore` if it contains anything sensitive, or keep keys out of it entirely.
- **FedRAMP:** cloud.gov holds a FedRAMP Moderate authorization. Review your agency's ATO requirements before storing sensitive data or credentials in the app environment.
- **Sandbox accounts** are free for federal employees but expire after 90 days. Use a project account (tied to an agency org) for persistent deployments.

---

## Authentication

The template does not include auth by default. For a public deployment, consider one of:

- **Static bearer token** — Add a middleware check in `server.py` that validates an `Authorization: Bearer <token>` header. Store the token as a secret env var.
- **mTLS** — Use your cloud provider's mTLS termination at the load balancer layer.
- **IP allowlist** — Most cloud providers support restricting inbound traffic to specific CIDR ranges (useful if you only need access from a corporate network or a specific Claude workspace IP).

For internal/team use, Railway and Fly.io both support private networking that avoids exposing the port publicly at all.

---

## Environment Variables Reference

| Variable | Required | Description |
|---|---|---|
| `MCP_TRANSPORT` | Yes | Set to `streamable-http` for all cloud deployments |
| `MCP_HOST` | No | Default `0.0.0.0` (bind all interfaces) |
| `MCP_PORT` | No | Default `8000`; must match your cloud provider's port config |
| Dataset API keys | Varies | Set as secrets in your provider's dashboard, never in source |
