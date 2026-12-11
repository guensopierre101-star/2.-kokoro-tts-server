import io
import os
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

MODEL_PATH = "kokoro-v1.0.fp16.onnx"
VOICES_PATH = "voices-v1.0.bin"

if not os.path.exists(MODEL_PATH):
    urllib.request.urlretrieve(
        "https://github.com",
        MODEL_PATH,
    )

if not os.path.exists(VOICES_PATH):
    urllib.request.urlretrieve(
        "https://github.com",
        VOICES_PATH,
    )

kokoro = Kokoro(MODEL_PATH, VOICES_PATH)

class TTSRequest(BaseModel):
    text: str
    voice: str = "af_bella"
    speed: float = 1.0

@app.get("/")
def home():
    return {"status": "Kokoro TTS API pare!"}

@app.post("/tts")
def generate_tts(req: TTSRequest):
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Tèks la vid")
    
    samples, sample_rate = kokoro.create(
        req.text, voice=req.voice, speed=req.speed, lang="en-us"
    )
    
    buffer = io.BytesIO()
    sf.write(buffer, samples, sample_rate, format="WAV")
    buffer.seek(0)
    
    return StreamingResponse(buffer, media_type="audio/wav")
