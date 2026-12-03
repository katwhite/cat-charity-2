from fastapi import FastAPI

# Импортируем главный роутер.
from app.api.routers import main_router
from app.core.config import settings

tags_metadata = [
    {
        "name": "charity_projects",
        "description": "Работа с целевыми проектами фонда.",
    },
    {
        "name": "donations",
        "description": "Работа с пожертвованиями.",
    },
]

# Создаётся объект приложения:
app = FastAPI(
    title=settings.app_title,
    description="API для благотворительного фонда поддержки котиков QRKot",
    version="0.1.0",
    openapi_tags=tags_metadata,
)

# Подключаем главный роутер к объекту приложения:
app.include_router(main_router)
