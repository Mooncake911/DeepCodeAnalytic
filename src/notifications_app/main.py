import asyncio
import aio_pika
import json
import logging
from src.notifications_app.config import settings

# Настройка логирования
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


async def process_notification(message: aio_pika.abc.AbstractIncomingMessage):
    async with message.process():
        try:
            data = json.loads(message.body.decode())
            logger.info("=" * 50)
            logger.info(f"ОТПРАВКА EMAIL НА: {data.get('recipient_email')}")
            logger.info(f"Тема: Новая реакция в системе!")
            logger.info(f"Привет, {data.get('recipient_name')}!")
            logger.info(f"Вам поставили: {data.get('reaction_type')}")
            logger.info(f"Автор: {data.get('author_name')}")

            if data.get('feedback_title'):
                logger.info(f"Заголовок: {data.get('feedback_title')}")
                logger.info(f"Контекст: {data.get('feedback_context')}")

            logger.info("ПИСЬМО УСПЕШНО ОТПРАВЛЕНО (LOGGED)")
            logger.info("=" * 50)
        except Exception as e:
            logger.error(f"Ошибка при обработке сообщения: {e}")


async def main():
    connection = await aio_pika.connect_robust(settings.RABBITMQ_URL)
    channel = await connection.channel()
    await channel.set_qos(prefetch_count=1)
    queue = await channel.declare_queue("notifications", durable=True)

    logger.info(" [*] Worker запущен. Ожидание уведомлений...")
    await queue.consume(process_notification)

    try:
        await asyncio.Future()
    finally:
        await connection.close()


if __name__ == "__main__":
    asyncio.run(main())
