from typing import Optional

from sqlalchemy import Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import CommonMixin
from app.models.base import AbstractBaseModel


class Donation(CommonMixin, AbstractBaseModel):
    comment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
