from fastapi import APIRouter, Depends, Header, Request
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from src.core.database import get_db
from src.schemas import reaction as schemas
from src.api_app.services import reaction_service

router = APIRouter()

async def get_current_user_id(x_user_id: int = Header(..., alias="X-User-ID")):
    return x_user_id

@router.post("/{target_id}/reactions", response_model=schemas.ReactionRead, status_code=201)
async def post_reaction(
    target_id: int,
    reaction_in: schemas.ReactionCreate,
    request: Request,
    current_user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    rabbitmq_url = request.app.state.settings.RABBITMQ_URL
    return await reaction_service.create_reaction(
        db, current_user_id, target_id, reaction_in, rabbitmq_url
    )

@router.patch("/me/sent/{reaction_id}", response_model=schemas.ReactionRead)
async def update_sent_reaction_feedback(
    reaction_id: int,
    update_in: schemas.ReactionUpdate,
    current_user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """Редактирование фидбека в отправленной мною реакции"""
    return await reaction_service.update_reaction_feedback(db, current_user_id, reaction_id, update_in)

@router.get("/me/received", response_model=List[schemas.ReactionRead])
async def get_received_reactions(
    current_user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """Список полученных мною реакций"""
    return await reaction_service.get_received_reactions(db, current_user_id)

@router.delete("/me/received/{reaction_id}", status_code=204)
async def delete_received_dislike(
    reaction_id: int,
    current_user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """Скрытие полученного дизлайка"""
    await reaction_service.delete_received_dislike(db, current_user_id, reaction_id)
    return None

@router.get("/{target_id}/stats", response_model=schemas.UserStats)
async def get_user_stats(
    target_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Общая статистика лайков и дизлайков пользователя"""
    likes = await reaction_service.get_user_likes_count(db, target_id)
    dislikes = await reaction_service.get_user_dislikes_count(db, target_id)
    return {
        "likes_count": likes,
        "dislikes_count": dislikes
    }
