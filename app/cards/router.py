from fastapi import APIRouter, Depends, status

from app.database import get_db
from app.cards import service
from app.cards.schemas import CardCreate, CardResponse
from app.auth.dependencies import check_owner                    # ⭐ NEW

router = APIRouter(
    prefix="/users/{user_id}/cards",
    tags=["Cards"],
    dependencies=[Depends(check_owner)],                         # ⭐ NEW
)


@router.post("/", response_model=CardResponse, status_code=status.HTTP_201_CREATED)
def create_card(user_id: int, body: CardCreate, db=Depends(get_db)):
    result = service.create_card(user_id, body, db)
    return result


@router.get("/", response_model=list[CardResponse])
def list_cards(user_id: int, db=Depends(get_db)):
    result = service.list_cards(user_id, db)
    return result


@router.delete("/{card_id}")
def delete_card(user_id: int, card_id: int, db=Depends(get_db)):
    result = service.delete_card(user_id, card_id, db)
    return result


@router.patch("/{card_id}/default", response_model=CardResponse)
def set_default_card(user_id: int, card_id: int, db=Depends(get_db)):
    result = service.set_default_card(user_id, card_id, db)
    return result