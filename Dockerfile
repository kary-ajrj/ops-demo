 ARG PYTHON_IMAGE=python:3.12-slim

 # ---- base: runtime dependencies + app code ----
FROM ${PYTHON_IMAGE} AS base
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /code
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app

# ---- Stage 1: test ----
FROM base AS test

COPY pytest.ini .
COPY tests ./tests
RUN pytest -q

# ---- Stage 2: runtime (the image you ship) ----
FROM base AS runtime

RUN useradd --create-home app_user
USER app_user

EXPOSE 8080
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080", "--no-access-log"]