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

@app.get("/")
def root():
    return{
        "service": app.title,
        "version": app.version,
        "description": app.description
    }

@app.get("/health")
def health_check():
    #note this will help me check the response when verifying the pipeline is functioning correctly in jenkins
    return {"status": "healthy"}

#note the data being validated coming in and going out
#in loginresponse and loginrequest
@app.post("/assess-login", response_model=LoginResponse)
def assess_login(request: LoginRequest):
    #this is to convert the LoginRequest Object to a dictionary
    #as detection_engine needs a dict param
    login_data = request.model_dump(mode="json")
    #implement exception handling to display appropriate error msg instead of generic HTTP 500
    try:
        return detection_engine(login_data)
    except UserNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail="User profile not found"
        )from error

    except DataUnavailableError as error:
        raise HTTPException(
            status_code=503,
            detail="Required data temporarily unavailable"
        )from error

    except InvalidDataError as error:
        raise HTTPException(
            status_code=500,
            detail = "Invalid internal dataset"
        )from error

    # returned data automatically validated in LoginResponse
    