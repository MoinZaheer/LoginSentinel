FROM python:3.13-slim
# changed to 3.13 to match the installation on laptop
WORKDIR /app

CMD ["python", "-c", "print('Hello from the CSY3056 AS1 Docker scaffold. You must adapt this Dockerfile for your own Python component.')"]