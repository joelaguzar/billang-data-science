from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from os import getenv

from .analytics import analyze_consumption
from .models import ConsumptionRequest, ConsumptionResult, HealthResult, RateSnapshot
from .rates import load_rates

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.rate_snapshot = load_rates()
    yield


app = FastAPI(title="BILLANG Data Science API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        getenv("BILLANG_APP_LH","http://localhost:8080"),
        getenv("BILLANG_APP_URI","http://127.0.0.1:8080"),
    ],
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

@app.exception_handler(RequestValidationError)
async def validation_error(_: Request, error: RequestValidationError):
    details = [
        {"loc": item["loc"], "msg": item["msg"], "type": item["type"]}
        for item in error.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": details})


@app.get("/api/v1/health")
def health(request: Request) -> HealthResult:
    return HealthResult(snapshot_id=request.app.state.rate_snapshot.snapshot_id)


@app.get("/api/v1/ds/rates")
def rates(request: Request) -> RateSnapshot:
    return request.app.state.rate_snapshot


@app.post("/api/v1/ds/analyze-consumption")
def analyze(request: ConsumptionRequest) -> ConsumptionResult:
    return analyze_consumption(request)
