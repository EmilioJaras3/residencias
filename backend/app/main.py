from __future__ import annotations

import logging
import time
from collections import defaultdict, deque

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.app.config import CORS_ORIGINS
from backend.app.db import close_all
from backend.app.routers.advisors import router as advisors_router
from backend.app.routers.assignments import router as assignments_router
from backend.app.routers.auth import router as auth_router
from backend.app.routers.companies import router as companies_router
from backend.app.routers.expedientes import router as expedientes_router
from backend.app.routers.graph import router as graph_router
from backend.app.routers.health import router as health_router
from backend.app.routers.outbox import router as outbox_router
from backend.app.routers.projects import router as projects_router
from backend.app.routers.rubrics import router as rubrics_router
from backend.app.routers.students import router as students_router

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("redresidencias")

app = FastAPI(title="RedResidencias UPCH API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple in-memory rate limiter: 120 requests per minute per client IP.
_rate_buckets: dict[str, deque] = defaultdict(deque)
_RATE_LIMIT = 120
_RATE_WINDOW = 60.0


@app.middleware("http")
async def rate_limit(request: Request, call_next):
    ip = request.client.host if request.client else "unknown"
    now = time.time()
    bucket = _rate_buckets[ip]
    while bucket and bucket[0] < now - _RATE_WINDOW:
        bucket.popleft()
    if len(bucket) >= _RATE_LIMIT:
        return JSONResponse(status_code=429, content={"detail": "rate limit exceeded"})
    bucket.append(now)
    response = await call_next(request)
    logger.info("%s %s %s", request.method, request.url.path, response.status_code)
    return response


@app.on_event("shutdown")
def _shutdown() -> None:
    close_all()


app.include_router(auth_router)
app.include_router(health_router)
app.include_router(students_router)
app.include_router(advisors_router)
app.include_router(companies_router)
app.include_router(projects_router)
app.include_router(assignments_router)
app.include_router(expedientes_router)
app.include_router(rubrics_router)
app.include_router(graph_router)
app.include_router(outbox_router)


@app.get("/")
def root():
    return {"service": "redresidencias-upch", "docs": "/docs"}
