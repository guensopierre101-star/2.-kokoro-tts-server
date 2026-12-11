FROM python:3.10-slim

RUN apt-get update && apt-get install -y espeak-ng libsndfile1 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Télécharger le modèle et les voix pendant le build (une seule fois)
RUN python -c "import urllib.request as u; \
base='https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'; \
[u.urlretrieve(base+f, f) for f in ('kokoro-v1.0.int8.onnx', 'voices-v1.0.bin')]" \
    && chmod 644 kokoro-v1.0.int8.onnx voices-v1.0.bin

COPY app.py .

EXPOSE 10000
CMD ["sh", "-c", "uvicorn app:app --host 0.0.0.0 --port ${PORT:-10000}"]
