FROM python:3.10-slim

RUN apt-get update && apt-get install -y espeak-ng libsndfile1 curl && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN BASE="https://github.com" && \
    curl -L "$BASE/kokoro-v1.0.fp16.onnx" -o kokoro-v1.0.fp16.onnx && \
    curl -L "$BASE/voices-v1.0.bin" -o voices-v1.0.bin

COPY app.py .

EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
