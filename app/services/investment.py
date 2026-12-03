from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.charity_project import CharityProject
from app.models.donation import Donation


async def invest(session: AsyncSession):
    """
    Универсальная функция инвестирования.
    Распределяет свободные пожертвования по открытым проектам.
    """
    # 1. Получаем все открытые проекты (те, что еще не собраны),
    # сортируем по дате создания
    projects_result = await session.execute(
        select(CharityProject)
        .where(CharityProject.fully_invested.is_(False))
        .order_by(CharityProject.create_date)
    )
    projects = projects_result.scalars().all()

    # 2. Получаем все свободные пожертвования, сортируем по дате создания
    donations_result = await session.execute(
        select(Donation)
        .where(Donation.fully_invested.is_(False))
        .order_by(Donation.create_date)
    )
    donations = donations_result.scalars().all()

    # Если нет проектов или пожертвований
    if not projects or not donations:
        return

    # 3. Жадный алгоритм распределения
    for donation in donations:
        # Сколько денег из этого пожертвования ещё осталось
        remaining_donation = donation.full_amount - donation.invested_amount

        for project in projects:
            # Сколько денег нужно проекту
            needed_for_project = project.full_amount - project.invested_amount

            # Сколько можем перевести в этот проект
            amount_to_invest = min(remaining_donation, needed_for_project)

            if amount_to_invest > 0:
                # Переводим деньги
                donation.invested_amount += amount_to_invest
                project.invested_amount += amount_to_invest

                # Обновляем остатки в переменных для текущей итерации
                remaining_donation -= amount_to_invest
                needed_for_project -= amount_to_invest

                # Если проект собрал нужную сумму, закрываем его
                if project.invested_amount == project.full_amount:
                    project.fully_invested = True
                    project.close_date = datetime.utcnow()

                # Сохраняем изменения в сессии
                session.add(project)

            # Если пожертвование закончилось, закрываем его и переходим дальше
            if remaining_donation == 0:
                donation.fully_invested = True
                donation.close_date = datetime.utcnow()
                session.add(donation)
                break  # Выходим из цикла по проектам

    # Фиксируем все изменения в БД
    await session.commit()
