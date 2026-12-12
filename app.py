import os
os.environ["ONNX_PROVIDER"] = "CPUExecutionProvider"

import io
import urllib.request
import soundfile as sf
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from kokoro_onnx import Kokoro

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Fichiers du modèle (même release GitHub = formats compatibles)
BASE_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
MODEL_FILE = "kokoro-v1.0.int8.onnx"   # ~88 MB
VOICES_FILE = "voices-v1.0.bin"        # toutes les voix (af_bella, am_onyx, ...)


def download_if_missing(filename: str):
    if not os.path.exists(filename):
        print(f"Telechajman {filename} ...")
        urllib.request.urlretrieve(BASE_URL + filename, filename)
        print(f"{filename} pare.")


download_if_missing(MODEL_FILE)
download_if_missing(VOICES_FILE)

kokoro = Kokoro(MODEL_FILE, VOICES_FILE)


class TTSRequest(BaseModel):
    text: str
    voice: str = "af_bella"
    speed: float = 1.0


def make_wav(text: str, voice: str, speed: float) -> io.BytesIO:
    if not text.strip():
        raise HTTPException(status_code=400, detail="Tèks la vid")

    try:
        samples, sample_rate = kokoro.create(
            text, voice=voice, speed=speed, lang="en-us"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erè TTS: {e}")

    buffer = io.BytesIO()
    sf.write(buffer, samples, sample_rate, format="WAV")
    buffer.seek(0)
    return buffer


@app.get("/")
def home():
    return {"status": "Kokoro TTS API pare!"}


@app.post("/tts")
def generate_tts(req: TTSRequest):
    buffer = make_wav(req.text, req.voice, req.speed)
    return StreamingResponse(buffer, media_type="audio/wav")


# Pou tès senp nan navigatè (telefòn): /speak?text=Hello
@app.get("/speak")
def speak(text: str = "Hello, how are you today?", voice: str = "af_bella", speed: float = 1.0):
    buffer = make_wav(text, voice, speed)
    return StreamingResponse(buffer, media_type="audio/wav")
