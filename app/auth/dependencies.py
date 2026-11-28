from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from app.core.database import get_db
from app.core import security
from fastapi import Depends,HTTPException,status
from sqlalchemy.orm  import Session
from app.auth import models

auth_scheme=HTTPBearer()
def get_current_user(credentail: HTTPAuthorizationCredentials=Depends(auth_scheme),db:Session=Depends(get_db)):
    token=credentail.credentials
    payload=security.token_decode(token,"access")
    if payload is None or payload.get("sub") is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Authentication Token",
            headers={"WWW-Authenticate","Bearer"}
        )
    email:str=payload.get("sub")
    user=db.query(models.AuthDB).filter(models.AuthDB.email==email).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_NOT_FOUND,
            detail="Invalid Authentication Token",
            headers={"WWW-Authenticate","Bearer"}
        )
    return user