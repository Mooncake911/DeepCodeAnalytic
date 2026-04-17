from enum import Enum as PyEnum
from datetime import datetime
from typing import Optional, TYPE_CHECKING
from sqlalchemy import String, ForeignKey, Enum, Boolean, DateTime, Text, func, Index, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import Base

if TYPE_CHECKING:
    from src.models.user import User


class ReactionType(PyEnum):
    LIKE = "LIKE"
    DISLIKE = "DISLIKE"


class Reaction(Base):
    __tablename__ = "reactions"

    id: Mapped[int] = mapped_column(primary_key=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    target_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)

    type: Mapped[ReactionType] = mapped_column(Enum(ReactionType), nullable=False)
    is_anonymous: Mapped[bool] = mapped_column(Boolean, default=False)

    feedback_title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    feedback_context: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Relationships
    author: Mapped["User"] = relationship(
        "User",
        foreign_keys=[author_id],
        back_populates="reactions_sent"
    )
    target: Mapped["User"] = relationship(
        "User",
        foreign_keys=[target_id],
        back_populates="reactions_received"
    )

    __table_args__ = (
        CheckConstraint('author_id != target_id', name='check_not_self'),
        CheckConstraint(
            "(type = 'LIKE') OR (type = 'DISLIKE' AND feedback_title IS NOT NULL AND LENGTH(TRIM(feedback_title)) > 0 AND feedback_context IS NOT NULL AND LENGTH(TRIM(feedback_context)) >= 50)",
            name='check_dislike_feedback'
        ),
        # Индекс для ограничения "одна реакция одному человеку в день"
        Index(
            'idx_unique_daily_reaction',
            author_id, target_id,
            unique=True,
            postgresql_where=(deleted_at == None)
        ),
    )
