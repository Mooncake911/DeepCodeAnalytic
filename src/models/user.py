from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List, TYPE_CHECKING
from src.core.database import Base

if TYPE_CHECKING:
    from src.models.reaction import Reaction


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str] = mapped_column(String(100))
    last_name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(255), unique=True)

    # Relationships с указанием foreign_keys для разрешения конфликта двух ключей в Reaction
    reactions_sent: Mapped[List["Reaction"]] = relationship(
        "Reaction",
        foreign_keys="Reaction.author_id",
        back_populates="author"
    )
    reactions_received: Mapped[List["Reaction"]] = relationship(
        "Reaction",
        foreign_keys="Reaction.target_id",
        back_populates="target"
    )

    @property
    def name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip() or "Unknown User"
