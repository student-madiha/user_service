from fastapi import FastAPI, Depends
from psycopg2.extras import RealDictCursor

from app.database import get_db
from app.auth.router import router as auth_router          # ⭐ NEW
from app.users.router import router as users_router
from app.addresses.router import router as addresses_router
from app.cards.router import router as cards_router

app = FastAPI(title="User Service", version="1.0.0")

app.include_router(auth_router)                            # ⭐ NEW
app.include_router(users_router)
app.include_router(addresses_router)
app.include_router(cards_router)


@app.get("/health")
def health_check(db=Depends(get_db)):
    with db.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute("SELECT 1 AS ok;")
        result = cur.fetchone()
    return {"status": "ok", "database": result["ok"] == 1}