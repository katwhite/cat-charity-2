from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.constants import PROJECT_NAME_MAX_LENGTH
from app.core.db import CommonMixin
from app.models.base import AbstractBaseModel


class CharityProject(CommonMixin, AbstractBaseModel):
    name: Mapped[str] = mapped_column(
        String(PROJECT_NAME_MAX_LENGTH), unique=True, nullable=False
    )
    description: Mapped[str] = mapped_column(Text, nullable=False)

    def __repr__(self):
        return f'<CharityProject(id={self.id}, name="{self.name}")>'
