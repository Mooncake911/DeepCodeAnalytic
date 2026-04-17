from fastapi import Request
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


async def get_db(request: Request):
    async_session_factory = request.app.state.db_session_factory
    async with async_session_factory() as session:
        yield session
