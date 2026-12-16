from fastapi import APIRouter, Depends

from app.database import get_db
from app.auth import service
from app.auth.schemas import LoginRequest, TokenResponse

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db=Depends(get_db)):
    result = service.login(body, db)
    return result