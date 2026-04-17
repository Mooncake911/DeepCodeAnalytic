from src.core.config import RabbitMQSettings

class NotificationSettings(RabbitMQSettings):
    """Настройки уведомлений: ТОЛЬКО RabbitMQ. Доступа к БД нет."""
    pass

settings = NotificationSettings()
