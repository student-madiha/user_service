from fastapi import APIRouter, Depends, status

from app.database import get_db
from app.addresses import service
from app.addresses.schemas import AddressCreate, AddressResponse, AddressUpdate
from app.auth.dependencies import check_owner                    # ⭐ NEW

router = APIRouter(
    prefix="/users/{user_id}/addresses",
    tags=["Addresses"],
    dependencies=[Depends(check_owner)],                         # ⭐ NEW
)


@router.post("/", response_model=AddressResponse, status_code=status.HTTP_201_CREATED)
def create_address(user_id: int, body: AddressCreate, db=Depends(get_db)):
    result = service.create_address(user_id, body, db)
    return result


@router.get("/", response_model=list[AddressResponse])
def list_addresses(user_id: int, db=Depends(get_db)):
    result = service.list_addresses(user_id, db)
    return result


@router.patch("/{address_id}", response_model=AddressResponse)
def update_address(user_id: int, address_id: int, body: AddressUpdate, db=Depends(get_db)):
    result = service.update_address(user_id, address_id, body, db)
    return result


@router.delete("/{address_id}")
def delete_address(user_id: int, address_id: int, db=Depends(get_db)):
    result = service.delete_address(user_id, address_id, db)
    return result


@router.patch("/{address_id}/default", response_model=AddressResponse)
def set_default_address(user_id: int, address_id: int, db=Depends(get_db)):
    result = service.set_default_address(user_id, address_id, db)
    return result