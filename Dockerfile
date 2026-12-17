# Small Python base image keeps the build fast.
FROM python:3.12-slim

WORKDIR /srv
ENV PYTHONUNBUFFERED=1

# Install dependencies first so Docker can cache this layer.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

# Name shown in every log line and /health (override with APP_OWNER).
ENV APP_OWNER="mohamed abdella - 20222022685"

EXPOSE 5000
# gunicorn is a production server; Flask's dev server is not.
CMD ["gunicorn", "-b", "0.0.0.0:5000", "-w", "2", "app.main:app"]
