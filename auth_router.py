from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_db
from models import User
from schemas import LoginRequest, TokenResponse
from security import verify_password
from auth import create_access_token

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post("/login", response_model=TokenResponse)
def login(
    request: LoginRequest,
    db: Session = Depends(get_db)
) -> TokenResponse:

    user = db.scalar(
        select(User).where(User.email == request.email)
    )

    if user is None or not verify_password(
        user.hashed_password, request.password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    token = create_access_token(
        user_id=user.user_id,
        role=user.role.value
    )

    return TokenResponse(access_token=token)