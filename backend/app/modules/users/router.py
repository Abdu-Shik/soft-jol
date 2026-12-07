from fastapi import APIRouter, HTTPException, status

from app.core.security import create_token, decode_token
from app.modules.users import service
from app.modules.users.dependencies import CurrentUser, SessionDep
from app.modules.users.models import User
from app.modules.users.schemas import (
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenPair,
    UserRead,
)

auth_router = APIRouter(prefix="/auth", tags=["auth"])
users_router = APIRouter(prefix="/users", tags=["users"])


def _token_pair(user: User) -> TokenPair:
    return TokenPair(
        access_token=create_token(user.id, "access"),
        refresh_token=create_token(user.id, "refresh"),
    )


@auth_router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register(data: RegisterRequest, session: SessionDep) -> User:
    try:
        return await service.register(session, data)
    except service.EmailTakenError:
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered") from None


@auth_router.post("/login", response_model=TokenPair)
async def login(data: LoginRequest, session: SessionDep) -> TokenPair:
    user = await service.authenticate(session, data.email, data.password)
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password")
    return _token_pair(user)


@auth_router.post("/refresh", response_model=TokenPair)
async def refresh(data: RefreshRequest, session: SessionDep) -> TokenPair:
    user_id = decode_token(data.refresh_token, "refresh")
    user = await service.get_by_id(session, user_id) if user_id else None
    if user is None or not user.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired refresh token")
    return _token_pair(user)


@users_router.get("/me", response_model=UserRead)
async def me(user: CurrentUser) -> User:
    return user
