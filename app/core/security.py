import pwdlib
from datetime import datetime, timezone, timedelta
from app.core.config import settings
import jwt
from pwdlib import PasswordHash



password_hash=PasswordHash.recommended()

def hashed_password(plain_password: str)->str:
    return password_hash.hash(plain_password)

def verify_password(plain_password: str, hashed_password: str)->bool:
    return password_hash.verify(plain_password,hashed_password)

def create_access_token(data: dict)->str:
    to_encode=data.copy()
    expire=datetime.now(timezone.utc)+timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp":expire,"type":"access"})
    access_token=jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    return access_token

def create_refresh_token(data: dict)-> str:
    to_encode=data.copy()
    expire=datetime.now(timezone.utc)+timedelta(days=settings.REFRES_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp":expire,"type":"refresh"})
    refresh_token=jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    return refresh_token

def create_verify_email_token(email:str)->str:
    to_encode={"sub":email,"type":"email_verify","exp":datetime.now(timezone.utc)+timedelta(minutes=30)}
    verify_email_token=jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    return verify_email_token

def token_decode(token: str, expected_type: str)->dict|None:
    try:
        payload=jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        if payload.get("type")!=expected_type:
            return None
        return payload
    except jwt.PyJWTError:
        return None