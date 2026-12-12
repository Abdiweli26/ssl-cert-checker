FROM python:3.9-slim

WORKDIR /app

COPY ssl_check.py .

RUN useradd appuser

USER appuser

ENTRYPOINT ["python", "ssl_check.py"]