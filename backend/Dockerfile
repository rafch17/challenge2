# Base Python
FROM python:3.11-slim

# Instalamos Redis server
RUN apt-get update && \
    apt-get install -y redis-server && \
    rm -rf /var/lib/apt/lists/*

# Directorio de trabajo
WORKDIR /app

# Copiamos requirements y código
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

# Variables de entorno
ENV PYTHONUNBUFFERED=1
ENV REDIS_PORT=6379

# Exponemos puerto de Flask
EXPOSE 3001

# Comando para levantar Redis y la API
CMD redis-server --daemonize yes && python app.py
