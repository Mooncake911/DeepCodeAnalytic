from src.core.config import DatabaseSettings, RabbitMQSettings

class ApiSettings(DatabaseSettings, RabbitMQSettings):
    """Настройки API: База + Сообщения + Специфика API."""
    APP_TITLE: str = "Reaction API"
    DEBUG: bool = True

settings = ApiSettings()
