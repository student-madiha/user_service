from fastapi import HTTPException
from psycopg2.extras import RealDictCursor

from app.auth.schemas import LoginRequest
from app.security import create_access_token, verify_password


def login(body: LoginRequest, db):
    with db.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(
            "SELECT id, password_hash, is_active FROM users WHERE email = %s;",
            (body.email,),
        )
        user = cur.fetchone()

    if user is None or not verify_password(body.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    if not user["is_active"]:
        raise HTTPException(status_code=403, detail="Account is deactivated")

    token = create_access_token(user["id"])
    return {"access_token": token, "token_type": "bearer"}