from datetime import datetime

from app.crud.base import CRUDBase
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import and_, select

from app.models.donation import Donation


class CRUDDonation(CRUDBase):
    ...


donation_crud = CRUDDonation(Donation)
