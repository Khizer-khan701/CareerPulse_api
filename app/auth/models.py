from sqlalchemy import Column, Integer, DateTime, Boolean, String
from datetime import datetime, timedelta, timezone
from app.core.database import Base

class AuthDB(Base):
    __tablename__="users"
    id=Column(Integer, index=True, primary_key=True)
    full_name=Column(String, nullable=False)
    email= Column(String,nullable=False, index=True,unique=True)
    hashed_password=Column(String, nullable=False)
    is_verified=Column(Boolean,default=False)
    auth_provider=Column(String,default="local")
    created_at=Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))