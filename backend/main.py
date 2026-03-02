from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import Base, engine
from routes import auth_router, reports_router, export_router
from routes.stats import router as stats_router

app = FastAPI(title="BugScribe AI", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event() -> None:
    """Initialize database and log startup banner."""
    try:
        Base.metadata.create_all(bind=engine)
        banner = (
            "██████╗ ██╗   ██╗ ██████╗ ███████╗██████╗ ██████╗ ██╗██████╗ ███████╗\n"
            "██╔══██╗██║   ██║██╔════╝ ██╔════╝██╔══██╗██╔══██╗██║██╔══██╗██╔════╝\n"
            "██████╔╝██║   ██║██║  ███╗█████╗  ██████╔╝██████╔╝██║██████╔╝█████╗  \n"
            "██╔══██╗██║   ██║██║   ██║██╔══╝  ██╔══██╗██╔══██╗██║██╔══██╗██╔══╝  \n"
            "██████╔╝╚██████╔╝╚██████╔╝███████╗██║  ██║██║  ██║██║██████╔╝███████╗\n"
            "╚═════╝  ╚═════╝  ╚═════╝ ╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝╚═════╝ ╚══════╝\n"
        )
        print(banner)
    except Exception as exc:
        print(f"Startup error: {exc}")


@app.get("/health")
def health_check() -> dict:
    """Return service health status."""
    try:
        return {"status": "ok", "version": "1.0.0"}
    except Exception:
        return {"status": "error", "version": "1.0.0"}


app.include_router(auth_router, prefix="/api/auth", tags=["auth"])
app.include_router(reports_router, prefix="/api/reports", tags=["reports"])
app.include_router(export_router, prefix="/api/export", tags=["export"])
app.include_router(stats_router, prefix="/api/stats", tags=["stats"])
