# Notebook workspace

This directory is mounted into JupyterLab at `/home/jovyan/work`.

## Reusable service clients

The `dev_clients/` package provides small Python clients for services attached to the external Docker network `cl_shared_data`.

Start the Compose stack, open JupyterLab at `http://localhost:8888`, and create a notebook in this directory. Then:

```python
from dev_clients import weather, astronomy, cl, meta, services, ServiceError

# Known API endpoints
current_weather = weather.current()  # optional: weather.current("Malakoff, TX")
latest_astronomy = astronomy.latest()

# For CL and Meta, use the endpoint paths provided by those applications.
# Their API paths are intentionally not assumed here.
# example = cl.get("/your/read-only-json-endpoint")

# Check basic HTTP reachability without assuming a particular health route.
for name, client in services.items():
    try:
        result = client.get("/")
        print(f"{name}: responded with JSON ({type(result).__name__})")
    except ServiceError as exc:
        print(f"{name}: {exc}")
```

The clients use the internal Docker DNS names by default:

| Client | Default base URL |
| --- | --- |
| `weather` | `http://weather-web-1:5002` |
| `astronomy` | `http://astronomy-web-1:5003` |
| `cl` | `http://cl-web-1:5001` |
| `meta` | `http://meta-web-1:5004` |

Override a base URL by setting its environment variable before starting Jupyter: `WEATHER_SERVICE_URL`, `ASTRONOMY_SERVICE_URL`, `CL_SERVICE_URL`, or `META_SERVICE_URL`.

All clients return decoded JSON. They raise `ServiceError` for connection failures, unsuccessful HTTP responses, and non-JSON responses. The default request timeout is eight seconds. Use these clients for API access rather than mounting another project's database or source directory into Jupyter.
