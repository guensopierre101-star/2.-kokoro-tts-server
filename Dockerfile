FROM python:3.10-slim

RUN apt-get update && apt-get install -y espeak-ng libsndfile1 curl && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN python -c "import urllib.request; \
    urllib.request.urlretrieve('https://huggingface.co', 'kokoro.onnx'); \
    urllib.request.urlretrieve('https://github.com', 'voices.bin')"

COPY app.py .

EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
