# syntax=docker/dockerfile:1
# Базовый образ
FROM python:3.12-slim as python-base

# Конфигурация Python и Poetry
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    POETRY_VERSION=1.8.2 \
    POETRY_VIRTUALENVS_CREATE=false

# Установка системных зависимостей для PyTorch и OpenCV
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# --- Builder Stage (Сборка зависимостей) ---
FROM python-base as builder
# Гарантированная установка Poetry в системный PATH контейнера
RUN pip install "poetry==$POETRY_VERSION"

WORKDIR /app
COPY pyproject.toml poetry.lock ./
# Устанавливаем только prod-зависимости
RUN poetry install --no-root --only main

# --- Development Stage (Запуск) ---
FROM builder as development
# Устанавливаем dev-зависимости (Pytest и т.д.)
RUN poetry install --no-root
COPY . .

# Создаем non-root пользователя для безопасности (Кодекс этики: Безопасность ИИ)
RUN useradd -m ai_user && chown -R ai_user:ai_user /app
USER ai_user

# Точка входа FastAPI
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]