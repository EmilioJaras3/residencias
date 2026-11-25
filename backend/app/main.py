from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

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

app = FastAPI(title="RedResidencias UPCH API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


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
