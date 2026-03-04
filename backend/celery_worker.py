from app import create_app
from extensions import celery

app = create_app()
app.app_context().push()

# The celery instance is imported in other modules via `from extensions import celery`
# Run the worker using: celery -A celery_worker.celery worker --loglevel=info
