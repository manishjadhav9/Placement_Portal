@echo off
echo Starting PPA Backend Services...

cd backend
start cmd /k "..\venv\Scripts\activate && set FLASK_APP=app.py && set FLASK_ENV=development && flask run"
echo Flask API Started on port 5000.

echo Starting Celery Worker...
start cmd /k "..\venv\Scripts\activate && celery -A celery_worker.celery worker --loglevel=info -P solo"
echo Celery Worker Started.
