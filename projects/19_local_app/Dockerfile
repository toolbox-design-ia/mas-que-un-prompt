FROM python:3.15-slim

# No .pyc files, logs straight to `docker compose logs`
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HOST=0.0.0.0 \
    PORT=8000 \
    NOTES_FILE=/data/notes.json

WORKDIR /app

# Dependencies first: this layer is rebuilt only when the lock file changes
COPY requirements.lock .
RUN python -m pip install --no-cache-dir -r requirements.lock

COPY app.py notes.py ./
COPY templates templates
COPY static static

# Run as a normal user; /data holds the notes (a volume in compose.yaml)
RUN useradd --create-home app && mkdir /data && chown app /data
USER app

EXPOSE 8000
CMD ["python", "app.py"]
