# dev

A local dashboard for the applications and services in `~/dev`.

The dashboard provides a single web interface for viewing and opening those services. It does not replace them: each application remains responsible for its own data, database, collection jobs, schedulers, and API.

## Architecture

The `dev/` dashboard runs as a Flask application on port `5000`.

It uses two kinds of service URLs:

- `*_SERVICE_URL` — addresses the dashboard uses for server-side requests between containers.
- `*_PUBLIC_URL` — addresses the user's browser uses to open or embed a service.

Inside Docker, service URLs should use container DNS names. Public URLs should use addresses reachable from the browser, usually host ports on `localhost`.

## Connected services

The dashboard currently has routes for:

- Weather: current conditions, forecast, historical data, and control panel.
- Astronomy: overview, APOD, historical data, and control panel.
- Local listings (CL): listings and control panel, with Google sign-in and a signed SSO handoff.
- Facebook/Meta: overview and control panel pages.

The Meta service URL is currently used to build browser-facing links; `META_SERVICE_URL` is configured but is not currently used for server-side requests.

## Configuration

The application reads these environment variables:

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

The current Compose configuration supplies internal service addresses for the existing containers on the external `cl_shared_data` network and browser-facing addresses on localhost ports.

Set secrets in a local `.env` file or the deployment environment. Do not commit OAuth credentials or production secrets. Replace the development fallback secrets before exposing the dashboard beyond a trusted local network.

## Run with Docker Compose

The Compose service is named `dev` and the dashboard is available on port `5000`.

Start it with:

```bash
docker compose up -d --build
```

The connected service containers must already be running and reachable on the external Docker network named `cl_shared_data`.

Open:

```text
http://localhost:5000
```

To check the dashboard process:

```bash
curl http://localhost:5000/health
```

The health endpoint reports whether the dashboard itself is running; it does not verify the availability of each connected service.

## Run without Docker

Install the dependencies and start the Flask development server:

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Then open `http://localhost:5000`.

For a production deployment, use the included Gunicorn command from the Dockerfile rather than Flask's development server.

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
