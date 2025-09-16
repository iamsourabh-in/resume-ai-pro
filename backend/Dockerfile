FROM python:3.11-slim
WORKDIR /app

# Install system deps required by weasyprint and psycopg2
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libffi-dev \
    libxml2 \
    libxml2-dev \
    libxslt1-dev \
    libssl-dev \
    libcairo2 \
    libpango1.0-0 \
    libpangocairo-1.0-0 \
    shared-mime-info \
    gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY ./app ./app

ENV PYTHONUNBUFFERED=1
ENV DATABASE_URL=sqlite:///./dev.db
CMD ["/bin/sh", "-c", "python -m app.create_tables && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
