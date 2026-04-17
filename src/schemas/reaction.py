from pydantic import BaseModel, Field, ConfigDict, field_serializer
from datetime import datetime
from src.models.reaction import ReactionType


class ReactionCreate(BaseModel):
    type: ReactionType
    is_anonymous: bool = False
    feedback_title: str | None = Field(None, max_length=255, description="Краткий заголовок отзыва")
    feedback_context: str | None = Field(None, min_length=50, description="Подробный контекст отзыва (минимум 50 символов)")

    # Дополнительная валидация будет в сервисе для гибкости и в базе для надежности


class ReactionUpdate(BaseModel):
    is_anonymous: bool | None = None
    feedback_title: str | None = Field(None, max_length=255)
    feedback_context: str | None = None


class ReactionAuthor(BaseModel):
    name: str
    model_config = ConfigDict(from_attributes=True)


class ReactionRead(BaseModel):
    id: int
    type: ReactionType
    is_anonymous: bool
    author: ReactionAuthor
    feedback_title: str | None
    feedback_context: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

    @field_serializer('author')
    def serialize_author(self, author: ReactionAuthor):
        if self.is_anonymous:
            return {"name": "Аноним"}
        return author


class UserStats(BaseModel):
    likes_count: int
    dislikes_count: int
