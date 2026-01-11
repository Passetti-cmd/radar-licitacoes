from pydantic import BaseModel, EmailStr, validator
from typing import Optional
from datetime import date, datetime

# ---- Auth Schemas ----
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    created_at: datetime

    model_config = {
        "from_attributes": True
    }

class UserUpdate(BaseModel):
    name: str
    email: EmailStr

# ---- Keyword Schemas ----
class KeywordCreate(BaseModel):
    keyword: str

    @validator("keyword")
    def clean_keyword(cls, v: str) -> str:
        cleaned = v.strip().lower()
        if not cleaned:
            raise ValueError("Keyword não pode ser vazia ou composta apenas por espaços.")
        return cleaned

# ---- Tender & Match Schemas ----
class TenderOut(BaseModel):
    id: int
    title: str
    link: Optional[str]
    date_posted: Optional[date]
    origin: Optional[str]
    body: Optional[str]
    created_at: datetime

    model_config = {
        "from_attributes": True
    }

class MatchOut(BaseModel):
    id: int
    tender_id: int
    user_id: int
    keyword: str
    notified: bool

    model_config = {
        "from_attributes": True
    }

# ---- Token Schemas ----
class TokenData(BaseModel):
    id: int
