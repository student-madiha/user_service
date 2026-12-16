from fastapi import APIRouter, Depends, status

from app.database import get_db
from app.users import service
from app.users.schemas import UserCreate, UserResponse, UserUpdate
from app.auth.dependencies import check_owner                    # ⭐ NEW

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(body: UserCreate, db=Depends(get_db)):
    result = service.create_user(body, db)
    return result


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    dependencies=[Depends(check_owner)],                         # ⭐ NEW
)
def get_user(user_id: int, db=Depends(get_db)):
    result = service.get_user_by_id(user_id, db)
    return result


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    dependencies=[Depends(check_owner)],                         # ⭐ NEW
)
def update_user(user_id: int, body: UserUpdate, db=Depends(get_db)):
    result = service.update_user(user_id, body, db)
    return result


@router.delete(
    "/{user_id}",
    dependencies=[Depends(check_owner)],                         # ⭐ NEW
)
def deactivate_user(user_id: int, db=Depends(get_db)):
    result = service.deactivate_user(user_id, db)
    return result