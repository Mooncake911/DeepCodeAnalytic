from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from sqlalchemy.orm import selectinload
from datetime import datetime, date
from fastapi import HTTPException
from src.models.user import User
from src.models.reaction import Reaction, ReactionType
from src.schemas import reaction as schemas
from src.core.messaging import publish_notification, NotificationPayload


async def create_reaction(
        db: AsyncSession,
        author_id: int,
        target_id: int,
        reaction_in: schemas.ReactionCreate,
        rabbitmq_url: str
):
    if author_id == target_id:
        raise HTTPException(status_code=400, detail="You cannot react to yourself")

    if reaction_in.type == ReactionType.DISLIKE:
        is_title_empty = not reaction_in.feedback_title or not reaction_in.feedback_title.strip()
        context_len = len(reaction_in.feedback_context.strip()) if reaction_in.feedback_context else 0
        
        if is_title_empty or context_len < 50:
            raise HTTPException(
                status_code=400,
                detail="For dislikes, title is mandatory and context must be at least 50 characters long"
            )

    # Проверка: не было ли реакции от этого автора этому пользователю вообще
    query = select(Reaction).where(
        and_(
            Reaction.author_id == author_id,
            Reaction.target_id == target_id,
            Reaction.deleted_at == None
        )
    )
    result = await db.execute(query)
    if result.scalars().first():
        raise HTTPException(
            status_code=400,
            detail="You have already reacted to this user"
        )

    # Добавляем, если не было реакции
    db_reaction = Reaction(
        author_id=author_id,
        target_id=target_id,
        type=reaction_in.type,
        is_anonymous=reaction_in.is_anonymous,
        feedback_title=reaction_in.feedback_title,
        feedback_context=reaction_in.feedback_context
    )
    db.add(db_reaction)
    await db.commit()
    await db.refresh(db_reaction)

    # Отправляем уведомление о реакции
    target_user = await db.get(User, target_id)
    author_user = await db.get(User, author_id)
    
    if not target_user or not author_user:
        return db_reaction
    
    payload = NotificationPayload(
        recipient_email=str(target_user.email),
        recipient_name=str(target_user.first_name),
        reaction_type="Лайк" if db_reaction.type == ReactionType.LIKE else "Дизлайк",
        author_name="Аноним" if db_reaction.is_anonymous else str(author_user.name),
        feedback_title=db_reaction.feedback_title,
        feedback_context=db_reaction.feedback_context
    )
    
    await publish_notification(payload, rabbitmq_url)
    
    # Привязываем автора явно, чтобы Pydantic не пытался сделать lazy load
    db_reaction.author = author_user

    return db_reaction


async def update_reaction_feedback(
        db: AsyncSession,
        author_id: int,
        reaction_id: int,
        reaction_update: schemas.ReactionUpdate
):
    result = await db.execute(
        select(Reaction)
        .options(selectinload(Reaction.author))
        .where(Reaction.id == reaction_id)
    )
    db_reaction = result.scalars().first()

    if not db_reaction or db_reaction.author_id != author_id:
        raise HTTPException(status_code=404, detail="Reaction not found or access denied")

    if db_reaction.created_at.date() != date.today():
        raise HTTPException(status_code=400, detail="Feedback can only be edited on the same day it was created")

    update_data = reaction_update.model_dump(exclude_unset=True)
    
    # Если это дизлайк и обновляются поля фидбека - проверяем их
    if db_reaction.type == ReactionType.DISLIKE:
        title = update_data.get("feedback_title", db_reaction.feedback_title)
        context = update_data.get("feedback_context", db_reaction.feedback_context)
        
        is_title_empty = not title or not title.strip()
        context_len = len(context.strip()) if context else 0
        
        if is_title_empty or context_len < 50:
            raise HTTPException(
                status_code=400,
                detail="For dislikes, title cannot be empty and context must be at least 50 characters"
            )

    for key, value in update_data.items():
        setattr(db_reaction, key, value)

    await db.commit()
    await db.refresh(db_reaction)
    return db_reaction


async def get_received_reactions(
        db: AsyncSession,
        user_id: int
):
    result = await db.execute(
        select(Reaction)
        .options(selectinload(Reaction.author))
        .where(
            and_(Reaction.target_id == user_id, Reaction.deleted_at == None)
        )
        .order_by(Reaction.created_at.desc())
    )
    return result.scalars().all()


async def delete_received_dislike(
        db: AsyncSession,
        user_id: int,
        reaction_id: int
):
    db_reaction = await db.get(Reaction, reaction_id)

    if not db_reaction or db_reaction.target_id != user_id:
        raise HTTPException(status_code=404, detail="Reaction not found")

    if db_reaction.type != ReactionType.DISLIKE:
        raise HTTPException(status_code=400, detail="Only dislikes can be deleted by recipient")

    db_reaction.deleted_at = datetime.now()
    await db.commit()
    return True


async def get_user_likes_count(
        db: AsyncSession,
        target_id: int
):
    query = select(func.count(Reaction.id)).where(
        and_(
            Reaction.target_id == target_id,
            Reaction.type == ReactionType.LIKE,
            Reaction.deleted_at == None
        )
    )
    result = await db.execute(query)
    return result.scalar() or 0


async def get_user_dislikes_count(
        db: AsyncSession,
        target_id: int
):
    query = select(func.count(Reaction.id)).where(
        and_(
            Reaction.target_id == target_id,
            Reaction.type == ReactionType.DISLIKE,
            Reaction.deleted_at == None
        )
    )
    result = await db.execute(query)
    return result.scalar() or 0
