from fastapi import FastAPI
from sqlalchemy import text
from app.core.database import engine

app = FastAPI(title="CareerPulse API")


@app.get("/health")
def health_check():
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return {"status": "ok", "database": "Neon PostgreSQL connected"}