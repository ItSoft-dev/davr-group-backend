import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text

from app.core.config import settings
from app.core.database import engine, Base
from app.api import auth, services, fleet, testimonials, content, contacts, quotes, upload, dashboard, legal

Base.metadata.create_all(bind=engine)


def _ensure_admin_role_column() -> None:
    with engine.begin() as conn:
        columns = conn.execute(text("PRAGMA table_info(admins)")).fetchall()
        column_names = {col[1] for col in columns}
        if "role" not in column_names:
            conn.execute(text("ALTER TABLE admins ADD COLUMN role VARCHAR(50) DEFAULT 'operator' NOT NULL"))
            conn.execute(
                text(
                    "UPDATE admins SET role = CASE "
                    "WHEN username = 'admin' THEN 'super_admin' "
                    "WHEN username = 'manager' THEN 'manager' "
                    "ELSE 'operator' END"
                )
            )


_ensure_admin_role_column()

app = FastAPI(title=settings.APP_NAME, docs_url="/api/docs", redoc_url="/api/redoc")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(services.router)
app.include_router(fleet.router)
app.include_router(testimonials.router)
app.include_router(content.router)
app.include_router(contacts.router)
app.include_router(quotes.router)
app.include_router(upload.router)
app.include_router(dashboard.router)
app.include_router(legal.router)

os.makedirs(settings.UPLOAD_DIR, exist_ok=True)


@app.get("/api/health")
def health_check():
    return {"status": "ok", "app": settings.APP_NAME}
