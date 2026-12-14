# Образ сервісу «Афіша подій» для запуску через Docker та публікації в GHCR.

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

WORKDIR /app

# Залежності ставляться окремим шаром до коду, щоб правки в src/ не перевстановлювали пакети.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# В образ потрапляють лише код і залежності, без .env чи локальних файлів.
COPY src/ ./src/

# Сервіс працює від непривілейованого користувача.
RUN useradd --create-home --uid 1000 app && chown -R app:app /app
USER app

EXPOSE 8000

CMD ["python", "-m", "app"]
