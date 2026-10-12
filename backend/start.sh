
#!/bin/sh
set -eu

echo "Starting Celery worker..."
celery -A app.database.celery_app worker --loglevel=info &
CELERY_PID=$!

echo "Starting FastAPI..."
uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}" &
API_PID=$!

cleanup() {
    echo "Stopping FastAPI and Celery..."
    kill -TERM "$API_PID" "$CELERY_PID" 2>/dev/null || true
    wait "$API_PID" 2>/dev/null || true
    wait "$CELERY_PID" 2>/dev/null || true
}

trap cleanup INT TERM

# If either process exits, stop the other too.
while kill -0 "$API_PID" 2>/dev/null &&
      kill -0 "$CELERY_PID" 2>/dev/null; do
    sleep 1
done

cleanup
