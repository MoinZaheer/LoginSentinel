FROM python:3.13-slim AS base
# changed to 3.13 to match the installation on laptop

# prevents python from writing pycache files during a normal execution
ENV PYTHONDONTWRITEBYTECODE=1 
# ensures python doesnt temporarily hold output in a buffer before displaying it
ENV PYTHONUNBUFFERED=1


WORKDIR /app
# "." means the current directory i.e /app
COPY requirements.txt .
# --no-cache-dir prevents pip from retaining downloadId pkgs
RUN python -m pip install --no-cache-dir -r requirements.txt


# Test stage
FROM base AS test
COPY requirements-dev.txt .
RUN python -m pip install --no-cache-dir -r requirements-dev.txt
#creating the relative folder structure
#note this structure matches my repo directory
COPY src/ ./src/
COPY data/ ./data/
COPY tests/ ./tests/

CMD ["python", "-m", "pytest", "--cov=src", "--cov-branch", "--cov-report=term-missing"]


#Runtime Stage
FROM base AS runtime
# for runtime I will create a Linux user
# that only has access to read JSON files and serve HTTP requests
# user name is "appuser"
RUN useradd --system --create-home appuser
COPY src/ ./src/
COPY data/ ./data/
#dont need test directory for this
USER appuser
EXPOSE 8000
#port 8000

CMD ["python", "-m", "uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
