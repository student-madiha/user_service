from fastapi import HTTPException


def check_user_is_active(user_id: int, cur):
    cur.execute(
        "SELECT id FROM users WHERE id = %s AND is_active = TRUE;",
        (user_id,),
    )
    if cur.fetchone() is None:
        raise HTTPException(status_code=404, detail="User not found")