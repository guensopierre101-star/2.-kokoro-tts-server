import os
os.environ["ONNX_PROVIDER"] = "CPUExecutionProvider"

import io
import soundfile as sf
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from huggingface_hub import hf_hub_download
from kokoro_onnx import Kokoro

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Telechaje modèl quantize a (88 MB) ak vwa yo dirèkteman depi Hugging Face san URL
model_path = hf_hub_download(
    repo_id="onnx-community/Kokoro-82M-v1.0-ONNX",
    filename="onnx/model_quantized.onnx"
)
voices_path = hf_hub_download(
    repo_id="onnx-community/Kokoro-82M-v1.0-ONNX",
    filename="voices/af_bella.bin"
)

# Pou chaje tout vwa yo ansanm (af_bella ak am_onyx), nou itilize fichye vwa konplè a
import urllib.request
full_voices = "voices-v1.0.bin"
if not os.path.exists(full_voices):
    repo = "thewh1teagle/kokoro-onnx"
    tag = "model-files-v1.0"
    url = "https://" + "https://github.com" + repo + "/releases/download/" + tag + "/voices-v1.0.bin"
    urllib.request.urlretrieve(url, full_voices)

kokoro = Kokoro(model_path, full_voices)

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
