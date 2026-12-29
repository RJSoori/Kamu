# Build from dish_recogniser/:  docker build -f service/Dockerfile -t kamu-dish .
# Run:  docker run -p 8000:8000 -e DISH_SERVICE_SECRET=... -v "$PWD/models:/models:ro" kamu-dish
# The model files are mounted, not baked in, so they never end up in a registry by accident.
FROM python:3.12-slim

WORKDIR /app
COPY service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/preprocess.py service/main.py ./

ENV MODEL_DIR=/models
USER nobody
EXPOSE 8000
CMD ["uvicorn", "main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]
