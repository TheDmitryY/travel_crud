from fastapi import Depends
from app.domain.entities.response import APIResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.domain.services.auth import PasswordService, TokenService
from app.core.security.utils import ArgonPasswordHasher, JWTTokenService
from app.infrastructure.database.session import get_db
from app.infrastructure.database.models.users import User

security = HTTPBearer()

def get_password_service() -> PasswordService:
    return ArgonPasswordHasher()

def get_token_service() -> TokenService:
    return JWTTokenService()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    token_service: TokenService = Depends(get_token_service),
    db: AsyncSession = Depends(get_db)
) -> User:
    token = credentials.credentials
    sub = token_service.verify_token(token)
    if not sub:
        return APIResponse.error_response(
            errors="Could not validate credentials",
            status_code=401
            )
    try:
        user_id = int(sub)
    except ValueError:
        return APIResponse.error_response(
            errors="Invalid token subject",
            status_code=401
        )
    
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        return APIResponse.error_response(
            errors="User not found",
            status_code=401
        )
    if not user.is_active:
        return APIResponse.error_response(
            errors="Inactive user",
            status_code=400
        )        
    return user