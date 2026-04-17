from fastapi import FastAPI
from contextlib import asynccontextmanager
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select

from src.core.database import Base
from src.api_app.config import settings
from src.models.user import User
from src.api_app.api.v1.endpoints.reactions import router as reaction_router


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # --- Initialization ---

    # Создаем engine и фабрику сессий в рамках жизненного цикла приложения
    engine = create_async_engine(settings.DATABASE_URL, echo=settings.DEBUG)
    session_factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    # Сохраняем ресурсы в state
    _app.state.settings = settings
    _app.state.db_engine = engine
    _app.state.db_session_factory = session_factory

    # Startup: Создание таблиц и данных
    async with engine.begin() as conn:
        await conn.run_sync(lambda sync_conn: Base.metadata.create_all(sync_conn))

    async with session_factory() as db:
        result = await db.execute(select(User))
        if not result.scalars().first():
            users = [
                User(first_name="Иван", last_name="Иванов", email="ivan@example.com"),
                User(first_name="Петр", last_name="Петров", email="petr@example.com"),
                User(first_name="Анна", last_name="Сидорова", email="anna@example.com"),
            ]
            db.add_all(users)
            await db.commit()

    yield

    # --- Cleanup ---
    await engine.dispose()


app = FastAPI(
    title=settings.APP_TITLE,
    debug=settings.DEBUG,
    lifespan=lifespan
)

# Подключаем роутеры
app.include_router(reaction_router, prefix="/api/v1/users", tags=["reactions"])

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
