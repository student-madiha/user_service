from fastapi import HTTPException
from psycopg2.extras import RealDictCursor

from app.addresses.schemas import AddressCreate, AddressUpdate
from app.common import check_user_is_active

ADDRESS_COLUMNS = """
    id, user_id, label, line1, line2, city, state,
    postal_code, country, is_default, created_at
"""


def create_address(user_id: int, body: AddressCreate, db):
    with db.cursor(cursor_factory=RealDictCursor) as cur:
        check_user_is_active(user_id, cur)

        if body.is_default:
            cur.execute(
                "UPDATE addresses SET is_default = FALSE WHERE user_id = %s;",
                (user_id,),
            )

        cur.execute(
            f"""
            INSERT INTO addresses
                (user_id, label, line1, line2, city, state, postal_code, country, is_default)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING {ADDRESS_COLUMNS};
            """,
            (
                user_id, body.label, body.line1, body.line2, body.city,
                body.state, body.postal_code, body.country, body.is_default,
            ),
        )
        new_address = cur.fetchone()
    db.commit()
    return new_address


def list_addresses(user_id: int, db):
    with db.cursor(cursor_factory=RealDictCursor) as cur:
        check_user_is_active(user_id, cur)
        cur.execute(
            f"""
            SELECT {ADDRESS_COLUMNS}
            FROM addresses
            WHERE user_id = %s
            ORDER BY is_default DESC, created_at DESC;
            """,
            (user_id,),
        )
        addresses = cur.fetchall()
    return addresses


def update_address(user_id: int, address_id: int, body: AddressUpdate, db):
    data = body.model_dump(exclude_unset=True, exclude_none=True)
    if not data:
        raise HTTPException(status_code=400, detail="No fields to update")

    set_clause = ", ".join(f"{column} = %s" for column in data)
    values = list(data.values())
    values.append(address_id)
    values.append(user_id)

    with db.cursor(cursor_factory=RealDictCursor) as cur:
        check_user_is_active(user_id, cur)
        cur.execute(
            f"""
            UPDATE addresses
            SET {set_clause}
            WHERE id = %s AND user_id = %s
            RETURNING {ADDRESS_COLUMNS};
            """,
            values,
        )
        updated_address = cur.fetchone()
    if updated_address is None:
        raise HTTPException(status_code=404, detail="Address not found")
    db.commit()
    return updated_address


def delete_address(user_id: int, address_id: int, db):
    with db.cursor(cursor_factory=RealDictCursor) as cur:
        check_user_is_active(user_id, cur)
        cur.execute(
            """
            DELETE FROM addresses
            WHERE id = %s AND user_id = %s
            RETURNING id;
            """,
            (address_id, user_id),
        )
        deleted = cur.fetchone()
    if deleted is None:
        raise HTTPException(status_code=404, detail="Address not found")
    db.commit()
    return {"message": "Address deleted", "id": deleted["id"]}


def set_default_address(user_id: int, address_id: int, db):
    with db.cursor(cursor_factory=RealDictCursor) as cur:
        check_user_is_active(user_id, cur)

        cur.execute(
            "SELECT id FROM addresses WHERE id = %s AND user_id = %s;",
            (address_id, user_id),
        )
        if cur.fetchone() is None:
            raise HTTPException(status_code=404, detail="Address not found")

        cur.execute(
            "UPDATE addresses SET is_default = FALSE WHERE user_id = %s;",
            (user_id,),
        )
        cur.execute(
            f"""
            UPDATE addresses
            SET is_default = TRUE
            WHERE id = %s
            RETURNING {ADDRESS_COLUMNS};
            """,
            (address_id,),
        )
        default_address = cur.fetchone()
    db.commit()
    return default_address
