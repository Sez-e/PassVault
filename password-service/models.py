from pydantic import BaseModel
from typing import Optional

class PasswordBase(BaseModel):
    title: str
    website: Optional[str] = None
    username: Optional[str] = None

class PasswordCreate(PasswordBase):
    password: str

class Password(PasswordBase):
    id: int
    user_id: int
    encrypted_password: str

class PasswordUpdate(BaseModel):
    title: Optional[str] = None
    website: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None