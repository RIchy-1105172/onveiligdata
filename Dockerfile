FROM python:3.12-slim

WORKDIR /app

RUN useradd --create-home appuser
RUN mkdir -p /app/logs && chown appuser:appuser /app/logs

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=appuser:appuser app ./app

USER appuser

CMD ["python", "-m", "app.dataophalen"]