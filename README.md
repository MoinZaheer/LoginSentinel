# LoginSentinel

LoginSentinel is a stateless Python API that assesses a login attempt and recommends whether to allow it, require multi-factor authentication (MFA) or block it. Each assessment returns a score and the reasons behind it. The calling application is responsible for enforcing the decision.

Developed for CSY3056 — Development Operations and Software Testing at the University of Northampton. The repository includes synthetic user profiles and IP addresses for local testing.

[Setup](#getting-started) · [Architecture](#system-architecture) · [API examples](#assess-a-login) · [Tests](#automated-tests) · [Jenkins](#jenkins-pipeline) · [Logs](#monitoring) · [Rollback](#release-and-rollback)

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

The development requirements include the runtime packages, test tools and Bandit. To run the service without the test tools, install [requirements.txt](requirements.txt) instead. FastAPI handles HTTP requests, Pydantic validates the data and Uvicorn serves the application.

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

See [Monitoring](#monitoring) to compare the decision logs with HTTP status codes.

### Stop and remove the container

```powershell
docker stop loginsentinel-api
docker rm loginsentinel-api
```

The images remain available locally. After changing the source or datasets, rebuild the images and start a new container to use the changes.

## System architecture

![LoginSentinel architecture showing how FastAPI validates login requests, the detection engine reads the JSON datasets and the API returns and logs each decision](docs/diagrams/System%20Architecture%20Diagram.png)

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

Run the following commands from the repository root with the [development environment](#run-with-python) active. These apply the same Bandit scan and 95% combined coverage threshold as Jenkins.

```powershell
python -m bandit -r src
python -m pytest --cov=src --cov-branch --cov-report=term-missing --cov-fail-under=95 --cov-precision=2
```

To run just the [API tests](tests/test_api.py), use the following command. FastAPI’s `TestClient` runs the application in the test process, so Uvicorn can remain stopped.

```powershell
python -m pytest tests/test_api.py -v
```

The [test catalogue](tests/LoginSentinel_Unit_Test_Catalogue.md) describes the scoring rules, regression cases, dataset validation and API scenarios. Tests that simulate missing or corrupt datasets use temporary directories to protect the repository data.

| Suite | Cases | What it checks |
|---|---:|---|
| [Unit](tests/test_unit.py) | 101 | Individual rules, score boundaries and 48 combinations of risk factors |
| [Integration](tests/test_integration.py) | 12 | Complete assessments using temporary datasets, including combined risks and file failures |
| [Dataset validation](tests/test_validation.py) | 31 | Profile structure, IP address normalisation and duplicate JSON keys |
| [API](tests/test_api.py) | 20 | HTTP responses, input validation, log severity and omission of submitted identifiers from assessment messages |

The 164 cases include regression test `UT122`. It writes two profiles with the same user ID as raw JSON. A Python dictionary would discard the duplicate before the loader could see it. The [loader](src/component.py) checks key-value pairs during decoding and rejects duplicate keys before using either dataset.

## Jenkins pipeline

![Nine Jenkins stages from GitHub checkout to release archiving, including the security, coverage and smoke test gates](docs/diagrams/Jenkins%20pipeline%20diagram.png)

The [Jenkinsfile](Jenkinsfile) uses Windows batch commands. Run the job on a Windows agent with Git and access to a running Docker engine in Linux container mode. If Jenkins has several agents, ensure the job runs on a compatible one because the pipeline specifies `agent any`. Python and Bandit run inside the test image.

1. With Jenkins running, create a **Pipeline** job named `LoginSentinel`. Install the Pipeline and Git plugins if needed.
2. Select **Pipeline script from SCM** and choose **Git**. Use `https://github.com/MoinZaheer/LoginSentinel.git` with branch `*/main` and script path `Jenkinsfile`. Public read access needs no repository credentials.
3. Save the job and select **Build Now**. Check the revision in the build summary, then open **Console Output** and the stage view to inspect the results.

In the table, `N` is the Jenkins build number.

| Stage | Purpose and output |
|---|---|
| 1. Checkout | Fetch the configured Git revision into the workspace. |
| 2. Build Test Image | Install the development requirements in Docker and tag the test image `loginsentinel:test-N`. |
| 3. Security Analysis | Run Bandit on `src/`. A non-zero exit stops the build. This scan covers Python source, excluding dependency and base-image vulnerabilities. |
| 4. Automated Tests and Coverage | Run pytest once. A failing test or combined coverage below 95% prevents release packaging. |
| 5. Package Release | Use `git archive` to package the tracked files at `HEAD` as `dist/LoginSentinel-N.zip`. |
| 6. Build Release Image | Build the non-root runtime image and tag it `loginsentinel:release-N` on the agent. |
| 7. Smoke Test | Start a temporary container and check for HTTP 200 and `{"status":"healthy"}` on its internal `/health` endpoint. Allow up to five attempts and run cleanup on success or failure. |
| 8. Build Metadata | Record the build number, Git revision, Jenkins URL and image tag in `dist/build-info.txt`. |
| 9. Archive Release | Archive and fingerprint the ZIP and metadata separately so either missing file fails the stage. |

If a stage fails, inspect the first failing command in **Console Output**. A failed smoke test prevents archiving even though the image tag may already exist. Use a successful build as the release reference.

## Monitoring

With the [Docker container](#start-the-api) running, follow its logs in a second terminal.

```powershell
docker logs --follow --timestamps loginsentinel-api
```

Run the three [example assessments](#assess-a-login) in Swagger UI. Each returns HTTP 200 because the assessment completed. The application logs distinguish the outcomes by decision, risk level and score.

```text
Login assessment completed: decision=ALLOW risk_level=LOW risk_score=0
Login assessment completed: decision=MFA risk_level=MEDIUM risk_score=40
Login assessment completed: decision=BLOCK risk_level=HIGH risk_score=100
```

An unknown user produces a warning and HTTP 404. An unavailable dataset produces an error and HTTP 503. If `/health` succeeds while assessments fail, check the dataset files and permissions. The liveness check only confirms that the API can respond.

Assessment messages omit the submitted user ID, device ID and IP address. Uvicorn access logs may still contain the connecting client's address. Use synthetic requests for demonstrations. Press **Ctrl+C** to stop following the logs.

## Release and rollback

Jenkins retains the source ZIP and `build-info.txt` under **Build Artifacts**. The Docker image stays on the build agent’s Docker host. The pipeline does not publish an image to a registry or deploy the API automatically.

To verify a previous release, choose a successful build and read its image tag from `build-info.txt`. On the Docker host holding that image, run the commands below with port 8001 free. Leave the current service running while checking the previous version.

```powershell
$buildNumber = Read-Host "Previous successful Jenkins build number"
$image = "loginsentinel:release-$buildNumber"
docker image inspect $image --format '{{.Id}}'
docker run -d --name loginsentinel-check -p 127.0.0.1:8001:8000 $image
```

Once Uvicorn starts, check [health](http://127.0.0.1:8001/health) and run the [example assessment](#assess-a-login) through [Swagger UI on port 8001](http://127.0.0.1:8001/docs). Confirm the expected decision before switching versions. Remove the temporary container with `docker rm -f loginsentinel-check`.

For a local rollback, [stop and remove](#stop-and-remove-the-container) the current `loginsentinel-api` container. Start the verified image on the original port and repeat both checks.

```powershell
docker run -d --name loginsentinel-api -p 127.0.0.1:8000:8000 $image
```

If the old image is unavailable, extract the archived ZIP into a clean directory and follow the [Docker build steps](#run-with-docker) there. Revalidate the rebuilt image before use. The base image tag and indirect dependencies can change, so a rebuild may differ from the original image.
