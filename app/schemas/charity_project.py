from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict, field_validator


class CharityProjectBase(BaseModel):
    name: str = Field(..., min_length=5, max_length=100)
    description: str = Field(..., min_length=10)


class CharityProjectCreate(CharityProjectBase):
    full_amount: int = Field(..., gt=0)


class CharityProjectUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=5, max_length=100)
    description: Optional[str] = Field(None, min_length=10)
    full_amount: Optional[int] = Field(None, gt=0)

    @field_validator('name')
    @classmethod
    def name_cannot_be_null(cls, value: str | None):
        if value is None:
            error = 'Имя проекта не может быть пустым!'
            raise ValueError(error)
        return value

    @field_validator('description')
    @classmethod
    def description_cannot_be_null(cls, value: str | None):
        if value is None:
            error = 'Описание не может быть пустым!'
            raise ValueError(error)
        return value


class CharityProjectDB(CharityProjectCreate):
    id: int
    invested_amount: int
    fully_invested: bool
    create_date: datetime
    close_date: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)
