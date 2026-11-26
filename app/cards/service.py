from datetime import date

from fastapi import HTTPException
from psycopg2.extras import RealDictCursor

from app.common import check_user_is_active
from app.cards.schemas import CardCreate

CARD_COLUMNS = """
    id, user_id, cardholder_name, brand, last4,
    expiry_month, expiry_year, is_default, created_at
"""


def check_not_expired(month: int, year: int):
    today = date.today()
    if year < today.year or (year == today.year and month < today.month):
        raise HTTPException(status_code=400, detail="Card has expired")


def create_card(user_id: int, body: CardCreate, db):
    check_not_expired(body.expiry_month, body.expiry_year)

    with db.cursor(cursor_factory=RealDictCursor) as cur:
        check_user_is_active(user_id, cur)

        if body.is_default:
            cur.execute(
                "UPDATE cards SET is_default = FALSE WHERE user_id = %s;",
                (user_id,),
            )

        cur.execute(
            f"""
            INSERT INTO cards
                (user_id, cardholder_name, brand, last4,
                 expiry_month, expiry_year, payment_token, is_default)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING {CARD_COLUMNS};
            """,
            (
                user_id, body.cardholder_name, body.brand, body.last4,
                body.expiry_month, body.expiry_year, body.payment_token, body.is_default,
            ),
        )
        new_card = cur.fetchone()
    db.commit()
    return new_card


def list_cards(user_id: int, db):
    with db.cursor(cursor_factory=RealDictCursor) as cur:
        check_user_is_active(user_id, cur)
        cur.execute(
            f"""
            SELECT {CARD_COLUMNS}
            FROM cards
            WHERE user_id = %s
            ORDER BY is_default DESC, created_at DESC;
            """,
            (user_id,),
        )
        cards = cur.fetchall()
    return cards


def delete_card(user_id: int, card_id: int, db):
    with db.cursor(cursor_factory=RealDictCursor) as cur:
        check_user_is_active(user_id, cur)
        cur.execute(
            "DELETE FROM cards WHERE id = %s AND user_id = %s RETURNING id;",
            (card_id, user_id),
        )
        deleted = cur.fetchone()
    if deleted is None:
        raise HTTPException(status_code=404, detail="Card not found")
    db.commit()
    return {"message": "Card deleted", "id": deleted["id"]}


def set_default_card(user_id: int, card_id: int, db):
    with db.cursor(cursor_factory=RealDictCursor) as cur:
        check_user_is_active(user_id, cur)

        cur.execute(
            "SELECT id FROM cards WHERE id = %s AND user_id = %s;",
            (card_id, user_id),
        )
        if cur.fetchone() is None:
            raise HTTPException(status_code=404, detail="Card not found")

        cur.execute(
            "UPDATE cards SET is_default = FALSE WHERE user_id = %s;",
            (user_id,),
        )
        cur.execute(
            f"UPDATE cards SET is_default = TRUE WHERE id = %s RETURNING {CARD_COLUMNS};",
            (card_id,),
        )
        default_card = cur.fetchone()
    db.commit()
    return default_card