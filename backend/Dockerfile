# -------------------------------
#  ZamanBank AI Backend
# -------------------------------

FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# system packages
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libpq-dev curl \
    && rm -rf /var/lib/apt/lists/*

# copy and install Python deps
COPY requirements.txt ./requirements.txt
RUN pip install --upgrade pip && pip install -r requirements.txt

# copy the source code
COPY . .

EXPOSE 8000

# run the app
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
