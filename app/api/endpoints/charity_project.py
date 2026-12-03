from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.validators import check_name_duplicate, check_project_exists
from app.constants import AMOUNT_TOO_LOW, PROJECT_CLOSED, PROJECT_HAS_DONATIONS
from app.core.db import get_async_session
from app.crud.charity_project import charity_project_crud
from app.schemas.charity_project import (
    CharityProjectCreate, CharityProjectDB, CharityProjectUpdate
)
from app.services.investment import invest

router = APIRouter()
SessionDep = Annotated[AsyncSession, Depends(get_async_session)]


@router.get(
    '/',
    response_model=list[CharityProjectDB],
    response_model_exclude_none=True,
)
async def get_all_charity_projects(
    session: SessionDep,
):
    all_rooms = await charity_project_crud.get_multi(session)
    return all_rooms


@router.post(
    '/',
    response_model=CharityProjectDB,
    response_model_exclude_none=True
)
async def create_charity_project(
    charity_project: CharityProjectCreate,
    session: SessionDep,
):
    await check_name_duplicate(charity_project.name, session)
    new_project = await charity_project_crud.create(charity_project, session)
    await invest(session)
    await session.commit()
    await session.refresh(new_project)
    return new_project


@router.patch(
    '/{project_id}',
    response_model=CharityProjectDB,
    response_model_exclude_none=True
)
async def update_charity_project(
    project_id: int,
    obj_in: CharityProjectUpdate,
    session: SessionDep,
):
    charity_project = await check_project_exists(project_id, session)

    # 1. Нельзя редактировать закрытый проект
    if charity_project.fully_invested:
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail=PROJECT_CLOSED
        )

    # 2. Проверка уникальности имени
    if obj_in.name is not None and obj_in.name != charity_project.name:
        await check_name_duplicate(obj_in.name, session)

    # 3. Нельзя установить сумму меньше уже вложенной
    if (
        obj_in.full_amount is not None
    ) and (
        obj_in.full_amount < charity_project.invested_amount
    ):
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail=AMOUNT_TOO_LOW
        )

    charity_project = await charity_project_crud.update(
        charity_project, obj_in, session
    )
    await invest(session)
    await session.commit()
    await session.refresh(charity_project)
    return charity_project


@router.delete(
    '/{project_id}',
    response_model=CharityProjectDB,
    response_model_exclude_none=True
)
async def delete_charity_project(
    project_id: int,
    session: SessionDep,
):
    charity_project = await check_project_exists(project_id, session)

    # Нельзя удалить проект, в который уже были инвестированы средства.
    if charity_project.invested_amount > 0:
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail=PROJECT_HAS_DONATIONS
        )

    charity_project = await charity_project_crud.remove(
        charity_project,
        session
    )
    await session.commit()
    return charity_project
