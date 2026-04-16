from datetime import datetime
from pydantic import BaseModel, Field


class AuthRequestCode(BaseModel):
    phone: str = Field(min_length=7, max_length=20)


class AuthVerifyCode(BaseModel):
    phone: str = Field(min_length=7, max_length=20)
    code: str = Field(min_length=4, max_length=8)
    device_fingerprint: str | None = None


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class AuthSession(BaseModel):
    phone: str
    issued_at: datetime
    tokens: TokenPair
