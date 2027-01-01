# dev

A local dashboard and shared analytical workspace for the applications and services in `~/dev`.

The Flask dashboard provides a single web interface for viewing and opening those services. JupyterLab provides a separate workspace for Python exploration, analysis, and visualization. Neither replaces the applications: each project remains responsible for its own data, database, collection jobs, schedulers, and API.

## Architecture

The stack has two independent containers:

- **dev** — Flask dashboard on port `5000`.
- **dev-jupyter** — JupyterLab on port `8888`, available only through the local machine by default.

The dashboard uses two kinds of service URLs:

- `*_SERVICE_URL` — addresses the dashboard uses for server-side requests between containers.
- `*_PUBLIC_URL` — addresses the user's browser uses to open or embed a service.

Inside Docker, service URLs should use container DNS names. Public URLs should use addresses reachable from the browser, usually host ports on `localhost`.

JupyterLab joins the existing `cl_shared_data` Docker network, so notebooks can reach services on that network by their container DNS names. The notebook directory is mounted read/write; no project directories or service databases are mounted into Jupyter by default.

## Connected services

The dashboard currently has routes for:

- Weather: current conditions, forecast, historical data, and control panel.
- Astronomy: overview, APOD, historical data, and control panel.
- Local listings (CL): listings and control panel, with Google sign-in and a signed SSO handoff.
- Facebook/Meta: overview and control panel pages.

The Meta service URL is currently used to build browser-facing links; `META_SERVICE_URL` is configured but is not currently used for server-side requests.

## Configuration

The dashboard reads these environment variables:

| Variable | Purpose |
| --- | --- |
| `CL_SERVICE_URL` | Internal CL service address. |
| `WEATHER_SERVICE_URL` | Internal weather API address. |
| `ASTRONOMY_SERVICE_URL` | Internal astronomy service address. |
| `META_SERVICE_URL` | Internal Meta service address (reserved; not currently used by `app.py`). |
| `CL_PUBLIC_URL` | Browser-facing CL address; defaults to `CL_SERVICE_URL`. |
| `WEATHER_PUBLIC_URL` | Browser-facing weather address. |
| `ASTRONOMY_PUBLIC_URL` | Browser-facing astronomy address; defaults to `ASTRONOMY_SERVICE_URL`. |
| `META_PUBLIC_URL` | Browser-facing Meta address. |
| `CURRENT_LOCATION` | Optional location sent to the weather API when requesting current conditions. |
| `FLASK_SECRET_KEY` | Flask session signing key. |
| `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` | Google OAuth credentials for dashboard sign-in. |
| `SSO_SECRET` | Shared signing secret for the short-lived CL SSO handoff. |
| `JUPYTER_TOKEN` | Required password-like token for JupyterLab login. |

Create a local `.env` file beside `docker-compose.yml`. Set a long, unique `JUPYTER_TOKEN`, plus the Flask, Google OAuth, and SSO values needed by your deployment. Do not commit `.env`, OAuth credentials, or production secrets. Replace all development fallback secrets before exposing the dashboard beyond a trusted local network.

Example minimum Jupyter setting:

```dotenv
JUPYTER_TOKEN=replace-with-a-long-random-secret
```

## Run with Docker Compose

The Compose services are named `dev` and `jupyter`; the dashboard image is `dev:latest`.

The existing service containers must already be running and reachable on the external Docker network named `cl_shared_data`.

Start the stack:

```bash
docker compose up -d --build
```

Open the dashboard:

```text
http://localhost:5000
```

Open JupyterLab:

```text
http://localhost:8888
```

Sign in using the value of `JUPYTER_TOKEN` from your local `.env` file. Port 8888 is bound to `127.0.0.1`, so it is not directly exposed on other network interfaces. Do not change that binding or disable token authentication unless you have deliberately put an appropriate authenticated access layer in front of Jupyter.

Check the dashboard process:

```bash
curl http://localhost:5000/health
```

The health endpoint reports whether the dashboard itself is running; it does not verify the availability of each connected service or JupyterLab.

## Jupyter workspace

Notebooks are stored in the repository's `notebooks/` directory and persist across container recreation:

```text
notebooks/
├── weather/
├── water/
├── astronomy/
└── experiments/
```

Create these folders as needed. JupyterLab starts in `/home/jovyan/work`, which maps to `./notebooks` on the host.

The Jupyter container shares the `cl_shared_data` network with the existing services. From a notebook, use the relevant container DNS name and internal port to call an API. For example, the weather service configured for the dashboard is reachable at `http://weather-web-1:5002` from containers on that network.

The notebook container does not mount project directories or databases. Prefer accessing project data through the services' APIs. If direct file access becomes necessary, add narrowly scoped read-only mounts for the specific data directories rather than mounting the entire development tree writable.

## Run the Flask dashboard without Docker

Install the dependencies and start the Flask development server:

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Then open `http://localhost:5000`.

For a production deployment, use the included Gunicorn command from the Dockerfile rather than Flask's development server. JupyterLab remains a separate Docker Compose service.

## Routes

| Route | Purpose |
| --- | --- |
| `/` | Main dashboard. |
| `/weather` | Weather service page. |
| `/forecast` | Weather forecast page. |
| `/historical` | Weather historical-data page. |
| `/weather/control` | Weather control panel. |
| `/astronomy` | Astronomy service page. |
| `/apod` | Astronomy Picture of the Day. |
| `/astronomy/historical` | Astronomy historical-data page. |
| `/astronomy/control` | Astronomy control panel. |
| `/facebook` | Facebook/Meta service page. |
| `/facebook/control` | Facebook/Meta control panel. |
| `/listings` | Local listings; requires Google sign-in. |
| `/listings/control` | CL control panel; requires Google sign-in. |
| `/api/weather-metrics` | Weather values for the dashboard interface. |
| `/health` | Dashboard health check. |

## Google sign-in and CL SSO

Google sign-in is handled by the `dev/` dashboard. Register this OAuth redirect URI with the Google OAuth client:

```text
http://localhost:5000/auth/callback
```

If you access the dashboard using `127.0.0.1`, register that callback URI as well:

```text
http://127.0.0.1:5000/auth/callback
```

After sign-in, the dashboard creates a signed assertion for the CL service's SSO endpoint. The CL service must be configured with the matching `SSO_SECRET` and must validate the assertion's signature and age. The existing CL user record and permissions remain managed by CL.
