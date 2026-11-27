from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=8)


class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)


class ExpenseCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    amount: float = Field(gt=0)
    category: str = Field(min_length=1, max_length=50)


class ExpenseOut(BaseModel):
    id: int
    name: str
    amount: float
    category: str
    created_at: datetime
    owner_id: int | None = None

    model_config = ConfigDict(from_attributes=True)


class SalaryCreate(BaseModel):
    amount: float = Field(gt=0)
    month: int = Field(ge=1, le=12)
    year: int = Field(ge=1900, le=2100)


class SalaryOut(BaseModel):
    id: int
    amount: float
    month: int
    year: int
    created_at: datetime
    owner_id: int | None = None

    model_config = ConfigDict(from_attributes=True)


class TotalsOut(BaseModel):
    total_expenses: float
    total_salary: float
    remaining_amount: float



    
    