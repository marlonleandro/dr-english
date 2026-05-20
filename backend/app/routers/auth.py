from fastapi import APIRouter, Depends, HTTPException, status

from app.core.security import create_access_token, create_refresh_token, decode_token, verify_password
from app.repository import Repository, get_repository
from app.schemas import LoginRequest, RefreshTokenRequest, TokenResponse
from app.core.settings import get_settings

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, repo: Repository = Depends(get_repository)) -> TokenResponse:
    user = repo.get_auth_user_by_email(str(payload.email))
    if user is None or not user["isActive"] or not verify_password(payload.password, user["password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return _token_pair(user_id=user["id"], email=user["email"])


@router.post("/refresh", response_model=TokenResponse)
async def refresh(payload: RefreshTokenRequest) -> TokenResponse:
    current_user = decode_token(payload.refreshToken, expected_type="refresh")
    return _token_pair(user_id=current_user.id, email=current_user.email)


def _token_pair(user_id, email: str | None) -> TokenResponse:
    settings = get_settings()
    return TokenResponse(
        accessToken=create_access_token(user_id, email),
        refreshToken=create_refresh_token(user_id, email),
        expiresIn=settings.jwt_access_token_expire_minutes * 60,
    )
