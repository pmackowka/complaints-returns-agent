FROM python:3.11-slim

WORKDIR /app

RUN pip install --no-cache-dir fastapi==0.135.3 uvicorn==0.44.0

COPY main.py .
COPY data ./data

USER nobody

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

# docker build (z katalogu api/)
#        │
#        ▼
# ┌──────────────────────────────────────────┐
# │ Dockerfile                               │
# │ python:3.11-slim ──► /app                │
# │ pip: fastapi 0.135.3 + uvicorn 0.44.0    │
# │ COPY main.py i data/orders.json          │
# │ (bez test_main.py, bez klucza)           │
# └──────────────────────────────────────────┘
#        │ docker run (u nas docker compose up, krok 6)
#        ▼
# ┌──────────────────────────────────────────┐
# │ kontener: uvicorn main:app :8000         │
# │ użytkownik nobody, nie root              │
# │ ORDERS_API_KEY dostaje z zewnątrz        │
# │ (docker-compose.yml, krok 6)             │
# └──────────────────────────────────────────┘
#        │
#        ▼
# GET /orders/ZAM-1005 + X-API-Key ──► 200
# n8n w sieci Dockera woła usługę API na porcie 8000
