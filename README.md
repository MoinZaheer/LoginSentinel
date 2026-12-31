# LoginSentinel

LoginSentinel is a stateless Python API that assesses a login attempt and recommends whether to allow it, require multi-factor authentication (MFA) or block it. Each assessment returns a score and the reasons behind it. The calling application is responsible for enforcing the decision.

Developed for CSY3056 — Development Operations and Software Testing at the University of Northampton. The repository includes synthetic user profiles and IP addresses for local testing.

## Getting started

Clone the repository with Git or open PowerShell in your existing checkout. Choose either [Docker](#run-with-docker) or [local Python 3.13](#run-with-python).

```powershell
git clone https://github.com/MoinZaheer/LoginSentinel.git
cd LoginSentinel
```

## Run with Python

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m pip check
python -m uvicorn src.main:app --reload
```

The development requirements include the runtime packages and test tools. To run the service without the test tools, install [requirements.txt](requirements.txt) instead. FastAPI handles HTTP requests, Pydantic validates the data and Uvicorn serves the application.

Run Uvicorn from the repository root so the engine can find [user_profiles.json](data/user_profiles.json) and [blocked_ips.json](data/blocked_ips.json). Open [Swagger UI](http://127.0.0.1:8000/docs) to try the endpoints. Press **Ctrl+C** to stop the server.

## Run with Docker

Start Docker Desktop in Linux container mode and run these PowerShell commands from the repository root. Docker provides Python and the dependencies, so you can skip the local Python setup.

The [Dockerfile](Dockerfile) defines three stages. Both `test` and `runtime` inherit Python 3.13 and the API dependencies from `base`. Only `test` includes the test suite and development tools.

### Run the tests

```powershell
docker build --target test -t loginsentinel:test .
docker run --rm loginsentinel:test
$LASTEXITCODE
```

The container runs pytest with statement and branch coverage, then Docker removes it. Check that the tests pass and the exit code is `0` before continuing. Building the runtime image alone skips the tests.

### Start the API

Make sure port 8000 is free. If you started Uvicorn locally, stop it with **Ctrl+C** first.

```powershell
docker build --target runtime -t loginsentinel:local .
docker run -d --name loginsentinel-api -p 127.0.0.1:8000:8000 loginsentinel:local
```

The container runs in the background. Docker publishes the API on the local machine only.

### Verify the container

```powershell
docker ps
docker exec loginsentinel-api whoami
Invoke-RestMethod http://127.0.0.1:8000/health
```

Expect `appuser` for the non-root account and `healthy` for the service status. To check that the API can read the packaged datasets, open [Swagger UI](http://127.0.0.1:8000/docs) and [assess a login](#assess-a-login). The example should return `ALLOW`. Changing only the IP address to `192.0.2.50` should return `BLOCK` with a score of 100.

Inspect the startup messages and HTTP request logs with `docker logs loginsentinel-api`.

### Stop and remove the container

```powershell
docker stop loginsentinel-api
docker rm loginsentinel-api
```

The images remain available locally. After changing the source or datasets, rebuild the images and start a new container to use the changes.

## API

| Method | Path | Behaviour |
|---|---|---|
| GET | `/` | Returns the service name, version and description. |
| GET | `/health` | Returns `{"status":"healthy"}` when the API responds. This liveness check does not read the datasets. |
| POST | `/assess-login` | Checks a login attempt against the user profile and IP blocklist. |

### Assess a login

In Swagger UI, expand **POST /assess-login**, select **Try it out**, paste the following request and select **Execute**.

```json
{
  "user_id": "user_001",
  "device_id": "device_001",
  "country": "GB",
  "ip_address": "192.0.2.10",
  "recent_failed_attempts": 0
}
```

All five fields are required. Both identifiers must contain a non-whitespace character. The country must be two uppercase letters, the IP address must be an IPv4 or IPv6 string, and the failed attempt count must be a non-negative integer. The API rejects additional fields.

With the supplied datasets, this request returns HTTP 200 and the following JSON.

```json
{
  "user_id": "user_001",
  "risk_score": 0,
  "risk_level": "LOW",
  "decision": "ALLOW",
  "reasons": []
}
```

To try the other decisions, change one field at a time in the original request.

| Change | Score | Risk | Decision |
|---|---:|---|---|
| Set `recent_failed_attempts` to `5` | 40 | MEDIUM | MFA |
| Set `ip_address` to `"192.0.2.50"` | 100 | HIGH | BLOCK |

### How the score is calculated

An unrecognised device and an unrecognised country each add 25 points. Three or four recent failures add 20 points. Five or more add 40 points instead. A blocklisted IP overrides the total to 100 while preserving all applicable reasons.

| Score | Risk level | Decision |
|---|---|---|
| 0–29 | LOW | ALLOW |
| 30–59 | MEDIUM | MFA |
| 60–100 | HIGH | BLOCK |

### HTTP status codes

A completed assessment returns HTTP 200, including when the decision is `BLOCK`.

| Status | Meaning |
|---|---|
| 404 | The user ID has no matching profile. |
| 422 | The request failed validation. Inspect `detail` for the affected fields. |
| 500 | An internal dataset contains invalid data. |
| 503 | A required dataset is unavailable. |

## Automated tests

From the repository root, activate the development environment and run the full suite with statement and branch coverage.

```powershell
python -m pytest --cov=src --cov-branch --cov-report=term-missing
```

To run just the [API tests](tests/test_api.py), use the following command. FastAPI’s `TestClient` runs the application in the test process, so Uvicorn can remain stopped.

```powershell
python -m pytest tests/test_api.py -v
```

The [test catalogue](tests/LoginSentinel_Unit_Test_Catalogue.md) describes the scoring rules, regression cases, dataset validation and API scenarios. Tests that simulate missing or corrupt datasets use temporary directories to protect the repository data.
