from pydantic import BaseModel,Field,EmailStr,ConfigDict,model_validator
from datetime import datetime

class UserSignup(BaseModel):
    full_name: str=Field(min_length=2,max_length=60)
    email: EmailStr
    password: str=Field(min_length=8)
    confirm_password: str
    
    @model_validator(mode="after")
    def validator(self):
        if self.password!=self.confirm_password:
            raise ValueError("Password Does Not Match")
        return self
    
class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    full_name: str
    email: str
    is_verified: bool
    auth_provider: str
    created_at: datetime

    model_config=ConfigDict(from_attributes=True)

class TokenResponse(BaseModel):
    token: str
    token_type: str="bearer"

class ResfreshTokenResponse(BaseModel):
    ResponseToken: str