# Stage 1: Base - установка зависимостей
FROM python:3.12.0-slim AS base

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Stage 2: Shared - копирование общих доменных папок
FROM base AS shared
COPY src/core ./src/core
COPY src/models ./src/models
COPY src/schemas ./src/schemas

# Stage 3: API - финальный образ для Reaction API
FROM shared AS api
COPY src/api_app ./src/api_app
EXPOSE 8000
CMD ["uvicorn", "src.api_app.main:app", "--host", "0.0.0.0", "--port", "8000"]

# Stage 4: Notifications - финальный образ для Notification Processor
FROM shared AS notifications
COPY src/notifications_app ./src/notifications_app
CMD ["python", "-m", "src.notifications_app.main"]
