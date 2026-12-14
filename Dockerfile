FROM python:3.12-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 DATABASE=/data/schedule.db
WORKDIR /srv
RUN useradd --create-home --uid 10001 campus && mkdir /data && chown campus /data
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py domain.py storage.py ./
COPY templates/ templates/
COPY static/ static/
USER campus
EXPOSE 8000
HEALTHCHECK --interval=5s --timeout=3s --retries=6 CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/bookings?day=2026-01-01', timeout=2)"]
CMD ["waitress-serve", "--listen=0.0.0.0:8000", "--threads=8", "app:app"]

FROM runtime AS dev
USER root
COPY requirements-dev.txt .
RUN pip install --no-cache-dir -r requirements-dev.txt
USER campus
CMD ["python", "-m", "flask", "--app", "app", "run", "--host=0.0.0.0", "--port=8000", "--reload"]

FROM runtime AS production
