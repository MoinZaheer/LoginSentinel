from fastapi import FastAPI, HTTPException
from src.schemas import LoginRequest, LoginResponse
from src.component import (
    detection_engine,
    UserNotFoundError,
    InvalidDataError,
    DataUnavailableError
)

app = FastAPI(
    title= "LoginSentinel",
    description="Suspicious login detection and risk assessment API",
    version="1.0.0"
)