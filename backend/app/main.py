
from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware

from app.models.schemas import (
    PasswordRequest,
    GeneratePasswordRequest,
)
from app.services.password_analyzer import analyze_password
from app.services.password_generator import generate_password
from app.services.breach_checker import (
    check_password_breach,
    BreachCheckError,
)


app = FastAPI(
    title="CipherGauge API",
    description="Password Intelligence & Security Analyzer",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/")
def root():
    return {
        "message": "CipherGauge API is running.",
        "status": "operational",
    }


@app.post("/api/analyze")
def analyze(request: PasswordRequest, response: Response):
    response.headers["Cache-Control"] = "no-store"

    try:
        return analyze_password(request.password)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))


@app.post("/api/generate")
def generate(
    request: GeneratePasswordRequest,
    response: Response,
):
    response.headers["Cache-Control"] = "no-store"

    try:
        password = generate_password(request.length)
        return {
            "password": password,
            "length": len(password),
        }
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))


@app.post("/api/breach-check")
def breach_check(
    request: PasswordRequest,
    response: Response,
):
    response.headers["Cache-Control"] = "no-store"

    try:
        return check_password_breach(request.password)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    except BreachCheckError as error:
        raise HTTPException(status_code=503, detail=str(error))
