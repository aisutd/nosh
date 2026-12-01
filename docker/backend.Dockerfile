FROM python:3.13-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 \
    HOME=/home/nosh HF_HOME=/home/nosh/.cache/huggingface YOLO_CONFIG_DIR=/home/nosh/.config/Ultralytics
RUN apt-get update && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY Backend/requirements.txt docker/constraints.txt /tmp/
RUN python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
RUN python -m pip install --only-binary=opencv-python -c /tmp/constraints.txt -r /tmp/requirements.txt "lap>=0.5.12" && python -m pip check
RUN useradd --create-home --uid 10001 nosh
COPY --chown=nosh:nosh Backend/ /app/
RUN mkdir -p /app/data/chroma_db /app/models /home/nosh/.cache /home/nosh/.EasyOCR && chown -R nosh:nosh /app /home/nosh
USER nosh
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
