FROM python:3.13-alpine AS gateway-node

WORKDIR /app

COPY src/gateway.py .

CMD ["python", "-u", "gateway.py"]