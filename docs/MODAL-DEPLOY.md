# Cloud deployment (Modal, free)

Modal's Starter plan gives **$30/month of compute for free, with no credit
card**. It runs a normal Debian container, so the same app that runs on Render
runs here: FastAPI, the built React frontend, Tesseract with English / Bengali /
Simplified Chinese, all behind one public HTTPS URL.

## Currently active deployment

- URL: **https://bpi-bai3.onrender.com**
- Provider: Render Free
- Health check: `GET /api/health` → `{"status":"ok", ...}`

## Modal deployment (optional, not currently active)

- URL pattern: `https://<workspace>--bpi-web.modal.run`
- App: `bpi`
- Health check: `GET /api/health` → `{"status":"ok", ...}`

The earlier `abthehitler05--bpi-web.modal.run` deployment is no longer active;
the working public instance is the Render service above.

## Why Modal

| | |
| --- | --- |
| Cost | $0 — $30/month free compute credit, reset monthly |
| Card | Not required to sign up |
| Runtime | Custom Debian image, `apt` + `pip`, any Python/FastAPI app |
| Scaling | Scale to zero, or keep 1 warm container for instant responses |
| URL | `https://<workspace>--bpi-web.modal.run` |
| Persistence | Ephemeral container disk (like Render's free tier); export/backup first |

## Deploy

From the repository root:

```powershell
python -m pip install --upgrade modal
modal setup                      # one-time browser login
modal deploy deploy/modal_app.py
```

`modal setup` opens a browser and stores a token in `~/.modal.toml`. The first
deploy builds the image (npm build + pip install + Tesseract packages), which
takes a few minutes; later deploys reuse cached layers.

Optional — protect the public demo with HTTP Basic auth:

```powershell
$env:BPI_AUTH_USER = "demo"
$env:BPI_AUTH_PASS = "change-me"
modal deploy deploy/modal_app.py
```

When both variables are set, the browser shows its native login prompt. Unset
them and redeploy to make the demo open again.

## URL and operations

- The deploy output prints the web URL, e.g.
  `https://your-workspace--bpi-web.modal.run`.
- Redeploy after code changes with the same `modal deploy` command.
- `modal app list` / `modal app stop bpi` manage the app.
- Live logs: `modal app logs bpi`.

## Cost control

`deploy/modal_app.py` keeps **one warm container** (`min_containers=1`) so the
in-process OCR worker stays alive and the first request is fast. At 0.125 CPU /
512 MiB that is roughly **$7/month**, well inside the $30 credit.

For a zero-idle-cost demo, deploy with:

```powershell
$env:BPI_MIN_CONTAINERS = "0"
modal deploy deploy/modal_app.py
```

Requests then pay only while they run, but the container can be recycled between
an import request and the OCR worker finishing, so prefer the warm container
while demonstrating.

## Data

The database, uploads, exports and backups live under `/tmp/bpi-data` on the
container's local disk. Modal containers are ephemeral:

- data survives while the warm container lives;
- data is lost on redeploy, cold start or `modal app stop`.

That matches the previous Render free setup. Use **Exports** or **Backups** in
the app to keep anything important. To make data durable, attach a Modal Volume
(`modal.Volume.from_name(...)`) at `/data` — note that SQLite over a distributed
volume is best for a single writer, which is why `max_containers=1` is set.

## Compared with the Render blueprint

`render.yaml` / `Dockerfile` remain in the repo and work on Render's free tier.
This project currently uses the Render free service as its active public demo;
Modal remains an optional deployment target.
