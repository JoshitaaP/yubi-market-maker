FROM python:3.12.8-slim
WORKDIR /app
COPY . .
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
CMD ["python", "-m", "src.main", "--seed", "2026", "--steps", "20000"]
