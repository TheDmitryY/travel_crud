from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.domain.services.auth import PasswordService, TokenService
from app.domain.entities.response import APIResponse
from app.domain.models.auth import (
    LoginRequest, 
    RegisterRequest, 
    UserResponse, 
    TokenResponse, 
    RefreshTokenRequest
)
from app.infrastructure.dependecies.auth import (
    get_password_service, 
    get_token_service, 
    get_current_user
)
from app.infrastructure.database.session import get_db
from app.infrastructure.database.models.users import User

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register")
async def register(
    request: RegisterRequest,
    password_service: PasswordService = Depends(get_password_service),
    db: AsyncSession = Depends(get_db)
):
    username_result = await db.execute(select(User).where(User.username == request.username))
    if username_result.scalar_one_or_none():
        return APIResponse.error_response(
            errors="Username already registered",
            status_code=400
        )

    email_result = await db.execute(select(User).where(User.email == request.email))
    if email_result.scalar_one_or_none():
        return APIResponse.error_response(
            errors="Email already registered",
            status_code=400
        )

    hashed_password = password_service.hash(request.password)
    new_user = User(
        username=request.username,
        email=request.email,
        hashed_password=hashed_password,
        is_active=True
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    data = UserResponse.model_validate(new_user)
    return APIResponse.success_response(data=data, status_code=status.HTTP_201_CREATED)

@router.post("/login")
async def login(
    request: LoginRequest,
    password_service: PasswordService = Depends(get_password_service),
    token_service: TokenService = Depends(get_token_service),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(User).where(User.username == request.username))
    user = result.scalar_one_or_none()

    if not user or not password_service.verify_password(request.password, user.hashed_password):
        return APIResponse.error_response(
            errors="Invalid username or password",
            status_code=401
        )

    if not user.is_active:
        return APIResponse.error_response(
            errors="User account is inactive",
            status_code=401
        )

    access_token = token_service.create_access_token(user.id)
    refresh_token = token_service.create_refresh_token(user.id)

    data = TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token
    )
    return APIResponse.success_response(data=data)

@router.post("/refresh")
async def refresh_token(
    request: RefreshTokenRequest,
    token_service: TokenService = Depends(get_token_service),
    db: AsyncSession = Depends(get_db)
):
    sub = token_service.verify_token(request.refresh_token)
    if not sub:
        return APIResponse.error_response(
            errors="Invalid or expired refresh token",
            status_code=401
        )

    try:
        user_id = int(sub)
    except ValueError:
        return APIResponse.error_response(
            errors="Invalid token payload",
            status_code=401
        )

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        return APIResponse.error_response(
            errors="User not found",
            status_code=401
        )

    if not user.is_active:
        return APIResponse.error_response(
            errors="User is inactive",
            status_code=400
        )

    access_token = token_service.create_access_token(user.id)
    new_refresh_token = token_service.create_refresh_token(user.id)

    data = TokenResponse(
        access_token=access_token,
        refresh_token=new_refresh_token
    )
    return APIResponse.success_response(data=data)

@router.get("/me")
async def get_me(
    current_user: User = Depends(get_current_user)
):
    data = UserResponse.model_validate(current_user)
    return APIResponse.success_response(data=data)