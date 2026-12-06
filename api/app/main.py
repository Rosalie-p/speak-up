from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .routers import auth, reports, stats

app = FastAPI(
    title="Speak Up API",
    version="1.0.0",
    description="Citizen reporting and transparency platform (SDG 16).",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",") if o.strip()],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(reports.router)
app.include_router(stats.router)


@app.get("/health")
def health():
    return {"status": "ok"}
