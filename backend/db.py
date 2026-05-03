import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.pool import QueuePool

load_dotenv()

DB_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/hospital_db")

engine = create_engine(
    DB_URL,
    poolclass=QueuePool,
    pool_size=5,          # maintain 5 persistent connections
    max_overflow=10,      # allow 10 extra under load
    pool_pre_ping=True,   # auto-reconnect on stale connections
    pool_timeout=30,
)

def run_query(query: str, params: dict = None):
    with engine.begin() as conn:   # begin() auto-commits on success, rolls back on error
        result = conn.execute(text(query), params or {})
        try:
            rows = result.fetchall()
            return [dict(row._mapping) for row in rows]
        except Exception:
            return {"status": "success"}