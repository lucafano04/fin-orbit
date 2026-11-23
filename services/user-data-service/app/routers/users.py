from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.user import User, UserIdentity
from app.schemas.user import FindOrCreateUserRequest, UserResponse

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/find-or-create", response_model=UserResponse)
def find_or_create_user(
    payload: FindOrCreateUserRequest,
    db: Session = Depends(get_db),
):
    # look for existing user by provider + provider_user_id
    stmt = (
        select(User)
        .join(UserIdentity, UserIdentity.user_id == User.id)
        .where(
            UserIdentity.provider == payload.provider,
            UserIdentity.provider_user_id == payload.provider_user_id,
        )
    )
    existing = db.execute(stmt).scalar_one_or_none()
    if existing:
        return existing

    # create new user and identity in a single transaction
    new_user = User(
        display_name=payload.display_name,
        username=payload.username,
        avatar_url=payload.avatar_url,
    )
    db.add(new_user)
    db.flush()  # assegna new_user.id prima della foreign key

    new_identity = UserIdentity(
        user_id=new_user.id,
        provider=payload.provider,
        provider_user_id=payload.provider_user_id,
    )
    db.add(new_identity)
    db.commit()
    db.refresh(new_user)
    return new_user


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    responses={404: {"description": "User not found"}},
)
def get_user(user_id: UUID, db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user