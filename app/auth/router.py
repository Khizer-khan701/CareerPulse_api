from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from app.auth import models, schemas
from app.core.database import get_db
from app.core import security
from app.core.email_service import email_verification

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/signup", status_code=status.HTTP_201_CREATED)
def signup(
    user_data: schemas.UserSignup,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    user = db.query(models.AuthDB).filter(models.AuthDB.email == user_data.email).first()
    if user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User Already Registered",
        )
    hashed_pwd = security.hashed_password(user_data.password)
    new_user = models.AuthDB(
        full_name=user_data.full_name,
        email=user_data.email,
        hashed_password=hashed_pwd,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    verification_token = security.create_verify_email_token(user_data.email)
    background_tasks.add_task(email_verification, user_data.email, verification_token)
    return {"message": "User Registered Successfully. Please verify your email before logging in."}


@router.get("/verify-email")
def verify_email(token: str, db: Session = Depends(get_db)):
    payload = security.token_decode(token, expected_type="email_verify")
    if payload is None or payload.get("sub") is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or Expired Authentication Token",
        )
    email: str = payload.get("sub")
    user = db.query(models.AuthDB).filter(models.AuthDB.email == email).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User Not Found",
        )
    if user.is_verified:
        return {"message": "User Already Verified, You can login now"}

    user.is_verified = True
    db.commit()
    return {"message": "Your Email is Verified Successfully, You can login now"}


@router.post("/login", response_model=schemas.TokenResponse)
def login(user_data: schemas.UserLogin, db: Session = Depends(get_db)):
    user = db.query(models.AuthDB).filter(models.AuthDB.email == user_data.email).first()
    if user is None or not security.verify_password(user_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Email Or Password",
        )
    if not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Please verify your email address before logging in",
        )

    access_token = security.create_access_token({"sub": user.email})
    refresh_token = security.create_refresh_token({"sub": user.email})
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }

@router.post("/refresh", response_model=schemas.TokenResponse)
def refresh_tokens(body: schemas.RefreshTokenRequest, db: Session = Depends(get_db)):
    payload = security.token_decode(body.refresh_token, expected_type="refresh")
    if payload is None or payload.get("sub") is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )

    email: str = payload.get("sub")
    user = db.query(models.AuthDB).filter(models.AuthDB.email == email).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )

    new_access_token = security.create_access_token({"sub": user.email})
    new_refresh_token = security.create_refresh_token({"sub": user.email})
    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer",
    }


@router.get("/me", response_model=schemas.UserResponse)
def get_me(current_user: models.AuthDB = Depends(get_current_user)):
    return current_user