FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    COBSQUAY_DB=/app/data/cobsquay.sqlite

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend ./backend
COPY static ./static
COPY fixtures ./fixtures

ENV PYTHONPATH=/app/backend

EXPOSE 14811

CMD ["uvicorn", "cobsquay.app:app", "--host", "0.0.0.0", "--port", "14811"]