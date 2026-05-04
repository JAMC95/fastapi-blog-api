"""
FastAPI Blog API — application entry point.

Tables are created automatically on startup (development convenience).
For production, run migrations with: alembic upgrade head
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, engine

# ---------------------------------------------------------------------------
# Import all models so SQLAlchemy registers them before create_all()
# ---------------------------------------------------------------------------
import app.models.comment  # noqa: F401
import app.models.post  # noqa: F401
import app.models.user  # noqa: F401

from app.routers import auth, comments, posts, users

# Create tables (dev only — use Alembic in production)
Base.metadata.create_all(bind=engine)

# ---------------------------------------------------------------------------
# Application instance with full OpenAPI metadata
# ---------------------------------------------------------------------------
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="""
## FastAPI Blog API

A complete REST API for a blog platform demonstrating:

* **CRUD operations** via SQLAlchemy
* **JWT authentication** with protected routes
* **Data validation** with Pydantic v2
* **Relational data models** (Users → Posts → Comments)
* **Modular routing** with `APIRouter`
* **Proper HTTP status codes** and custom exception handling
    """,
    contact={
        "name": "FastAPI Blog API",
        "url": "https://github.com/example/fastapi-blog-api",
    },
    license_info={"name": "MIT"},
    openapi_tags=[
        {
            "name": "Authentication",
            "description": "Login with username/password → receive a JWT Bearer token.",
        },
        {
            "name": "Users",
            "description": "Register and manage user accounts.",
        },
        {
            "name": "Posts",
            "description": "Create, read, update, and delete blog posts.",
        },
        {
            "name": "Comments",
            "description": "Comment on blog posts.",
        },
        {
            "name": "Health",
            "description": "Liveness / readiness probes.",
        },
    ],
)

# ---------------------------------------------------------------------------
# CORS
# NOTE: In production, replace allow_origins=["*"] with your actual domains.
# ---------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------
app.include_router(auth.router, prefix=settings.API_V1_STR)
app.include_router(users.router, prefix=settings.API_V1_STR)
app.include_router(posts.router, prefix=settings.API_V1_STR)
app.include_router(comments.router, prefix=settings.API_V1_STR)


# ---------------------------------------------------------------------------
# Health / root endpoints
# ---------------------------------------------------------------------------
@app.get("/", tags=["Health"], summary="Root")
async def root() -> dict[str, str]:
    """Simple liveness check."""
    return {"status": "ok", "message": f"Welcome to {settings.PROJECT_NAME}"}


@app.get("/health", tags=["Health"], summary="Health check")
async def health_check() -> dict[str, str]:
    """Readiness probe."""
    return {"status": "healthy"}
