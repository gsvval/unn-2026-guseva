FROM python:3.14-alpine

ENV PYTHONUNBUFFERED=1
ENV DATABASE_PATH=/app/data/orders.db

WORKDIR /app

RUN pip install --no-cache-dir python-dotenv aiohttp

COPY bot ./bot

RUN mkdir -p /app/data

VOLUME ["/app/data"]

CMD ["python", "-m", "bot"]