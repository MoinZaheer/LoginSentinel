FROM python:3.13-slim AS base
# changed to 3.13 to match the installation on laptop

# prevents python from writing pycache files during a normal execution
ENV PYTHONDONTWRITEBYTECODE=1 
# ensures python doesnt temporarily hold output in a buffer before displaying it
ENV PYTHONUNBUFFERED=1


WORKDIR /app
# "." means the current directory i.e /app
COPY requirements.txt .
# --no-cache-dir prevents pip from retaining downloadwed pkgs
RUN python -m pip install --no-cache-dir -r requirements.txt
