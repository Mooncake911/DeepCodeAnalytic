import json
import aio_pika
from pydantic import BaseModel
from typing import Optional


class NotificationPayload(BaseModel):
    recipient_email: str
    recipient_name: str
    reaction_type: str
    author_name: str
    feedback_title: Optional[str] = None
    feedback_context: Optional[str] = None


async def publish_notification(payload: NotificationPayload, rabbitmq_url: str):
    connection = await aio_pika.connect_robust(rabbitmq_url)
    async with connection:
        channel = await connection.channel()

        await channel.declare_queue("notifications", durable=True)

        await channel.default_exchange.publish(
            aio_pika.Message(
                body=json.dumps(payload.model_dump()).encode(),
                delivery_mode=aio_pika.DeliveryMode.PERSISTENT
            ),
            routing_key="notifications",
        )
