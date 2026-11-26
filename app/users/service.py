from fastapi import HTTPException
from psycopg2.errors import UniqueViolation
from psycopg2.extras import RealDictCursor

from app.security import hash_password
from app.users.schemas import UserCreate, UserUpdate


def create_user(body: UserCreate, db):
    password_hash = hash_password(body.password)
    try:
        with db.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                INSERT INTO users (email, password_hash, first_name, last_name, phone)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id, email, first_name, last_name, phone,
                          is_active, created_at, updated_at;
                """,
                (body.email, password_hash, body.first_name, body.last_name, body.phone),
            )
            new_user = cur.fetchone()
        db.commit()
    except UniqueViolation:
        db.rollback()
        raise HTTPException(status_code=409, detail="Email already registered")
    return new_user


def get_user_by_id(user_id: int, db):
    with db.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(
            """
            SELECT id, email, first_name, last_name, phone,
                   is_active, created_at, updated_at
            FROM users
            WHERE id = %s;
            """,
            (user_id,),
        )
        user = cur.fetchone()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


def update_user(user_id: int, body: UserUpdate, db):
    data = body.model_dump(exclude_unset=True, exclude_none=True)
    if not data:
        raise HTTPException(status_code=400, detail="No fields to update")

    set_clause = ", ".join(f"{column} = %s" for column in data)
    values = list(data.values())
    values.append(user_id)

    with db.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(
            f"""
            UPDATE users
            SET {set_clause}, updated_at = NOW()
            WHERE id = %s AND is_active = TRUE
            RETURNING id, email, first_name, last_name, phone,
                      is_active, created_at, updated_at;
            """,
            values,
        )
        updated_user = cur.fetchone()
    if updated_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    db.commit()
    return updated_user


def deactivate_user(user_id: int, db):
    with db.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(
            """
            UPDATE users
            SET is_active = FALSE, updated_at = NOW()
            WHERE id = %s AND is_active = TRUE
            RETURNING id;
            """,
            (user_id,),
        )
        row = cur.fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="User not found or already inactive")
    db.commit()
    return {"message": "User deactivated", "id": row["id"]}