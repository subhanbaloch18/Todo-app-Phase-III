from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.responses import JSONResponse
from sqlmodel import SQLModel
from .database import engine
from .routes import auth, tasks, chat
from .config import settings
from .rate_limiter import limiter
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
import time
import logging
from datetime import datetime, timezone

# T004: Configure logging based on settings
log_level = getattr(logging, settings.log_level.upper(), logging.INFO)
if settings.debug:
    log_level = logging.DEBUG
logging.basicConfig(level=log_level, format="%(message)s")
logger = logging.getLogger("todo_api")


# T005: Error type mapping helper
def error_type_from_status(status_code: int) -> str:
    """Map HTTP status codes to error type strings."""
    mapping = {
        400: "validation_error",
        401: "unauthorized",
        403: "forbidden",
        404: "not_found",
        429: "rate_limited",
        500: "internal_error",
        503: "service_unavailable",
    }
    return mapping.get(status_code, "error")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("[STARTUP] Todo API starting up...")
    SQLModel.metadata.create_all(bind=engine)
    logger.info("[STARTUP] Database tables created/verified")
    yield
    # Shutdown
    logger.info("[SHUTDOWN] Todo API shutting down...")


# T014: Conditionally disable docs in production
app = FastAPI(
    title="Todo API",
    description="API for the Todo Full-Stack Web Application",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
)

# Add rate limiter to app state and middleware
app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)


# T006: RequestValidationError handler (400)
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    first_error = errors[0]["msg"] if errors else "Invalid input"
    return JSONResponse(
        status_code=400,
        content={
            "status_code": 400,
            "error": "validation_error",
            "message": f"Invalid input: {first_error}",
        },
    )


# T07: HTTPException handler (preserves status code, standardizes format)
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status_code": exc.status_code,
            "error": error_type_from_status(exc.status_code),
            "message": exc.detail,
        },
    )


# Starlette HTTPException handler (catches unmatched routes, etc.)
@app.exception_handler(StarletteHTTPException)
async def starlette_http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status_code": exc.status_code,
            "error": error_type_from_status(exc.status_code),
            "message": exc.detail,
        },
    )


# T008: RateLimitExceeded handler (429)
@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    return JSONResponse(
        status_code=429,
        content={
            "status_code": 429,
            "error": "rate_limited",
            "message": "Rate limit exceeded. Please try again later.",
        },
    )


# T009: Generic Exception catch-all handler (500)
@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    timestamp = datetime.now(timezone.utc).isoformat()
    logger.error(
        "[ERROR] %s | %s: %s | %s %s",
        timestamp,
        type(exc).__name__,
        str(exc),
        request.method,
        request.url.path,
    )
    return JSONResponse(
        status_code=500,
        content={
            "status_code": 500,
            "error": "internal_error",
            "message": "An internal error occurred. Please try again later.",
        },
    )


# T010: Request logging middleware
@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    duration_ms = (time.time() - start_time) * 1000
    timestamp = datetime.now(timezone.utc).isoformat()
    logger.info(
        "[REQUEST] %s | %s %s | %s | %.0fms",
        timestamp,
        request.method,
        request.url.path,
        response.status_code,
        duration_ms,
    )
    return response


# CORS configuration
cors_origins = settings.cors_origins.split(",")
cors_origins.extend([
    "http://localhost:3000",
    "http://localhost:3001",
    "https://localhost:3000",
    "https://localhost:3001",
    "http://127.0.0.1:3000",
    "https://*.vercel.app",
    "https://*.railway.app",
])

unique_cors_origins = []
for origin in cors_origins:
    origin = origin.strip()
    if origin and origin not in unique_cors_origins:
        unique_cors_origins.append(origin)

app.add_middleware(
    CORSMiddleware,
    allow_origins=unique_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="")
app.include_router(tasks.router, prefix="")
app.include_router(chat.router, prefix="")


@app.get("/")
def read_root():
    return {"message": "Todo API - Welcome!", "version": "1.0.0"}


@app.get("/health")
def health_check():
    return {"status": "healthy", "database": "connected"}
