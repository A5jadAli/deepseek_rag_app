from pydantic import BaseModel, EmailStr, Field
from typing import Optional

class UserRegistrationSchema(BaseModel):
    """
    Schema for user registration requests.
    """
    username: str = Field(..., min_length=3, max_length=50, description="The user's username")
    email: EmailStr = Field(..., description="The user's email address")
    password: str = Field(..., min_length=6, description="The user's password")

    class Config:
        schema_extra = {
            "example": {
                "username": "johndoe",
                "email": "johndoe@example.com",
                "password": "secret123"
            }
        }

class UserLoginSchema(BaseModel):
    """
    Schema for user login requests.
    """
    username: str = Field(..., description="The user's username")
    password: str = Field(..., description="The user's password")

    class Config:
        schema_extra = {
            "example": {
                "username": "johndoe",
                "password": "secret123"
            }
        }

class TokenSchema(BaseModel):
    """
    Schema for JWT tokens.
    """
    access_token: str
    token_type: str

    class Config:
        schema_extra = {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c",
                "token_type": "bearer"
            }
        }

class TokenDataSchema(BaseModel):
    """
    Schema for token data.
    """
    username: Optional[str] = None