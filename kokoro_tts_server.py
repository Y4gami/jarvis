#!/usr/bin/env python3
"""
Kokoro TTS Server - OpenAI-compatible TTS endpoint using Kokoro
"""
import os
import sys
import subprocess
import tempfile
import soundfile as sf
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
import uvicorn

app = FastAPI(title="Kokoro TTS Server")

KOKORO_SCRIPT = "/home/jarvis/kokoro_tts.py"

class TTSRequest(BaseModel):
    model: str = "tts-1"
    voice: str = "alloy"
    input: str
    response_format: str = "mp3"
    speed: float = 1.0

@app.post("/v1/audio/speech")
async def text_to_speech(request: TTSRequest):
    try:
        # Map generic voice to kokoro voice
        voice_map = {
            "alloy": "em_alex",
            "nova": "ef_dora", 
            "shimmer": "af_heart",
            "echo": "bm_george",
            "fable": "bf_emma",
            "onyx": "bm_lewis",
            "sage": "am_onyx"
        }
        kokoro_voice = voice_map.get(request.voice, "em_alex")
        
        # Generate using Kokoro
        env = os.environ.copy()
        env["ESPEAKNG_LIBRARY_PATH"] = "/tmp/piper/libespeak-ng.so.1.52.0.1"
        env["LD_LIBRARY_PATH"] = "/tmp/piper"
        env["PYTHONPATH"] = "/home/jarvis/.local/lib/python3.12/site-packages"
        
        result = subprocess.run(
            [
                "python3", KOKORO_SCRIPT,
                kokoro_voice,
                request.input
            ],
            capture_output=True,
            text=True,
            env=env,
            timeout=60
        )
        
        if result.returncode != 0:
            return HTTPException(status_code=500, detail=f"Kokoro error: {result.stderr}")
        
        # Read generated audio
        audio_path = result.stdout.strip()
        if not audio_path or not os.path.exists(audio_path):
            return HTTPException(status_code=500, detail="No audio generated")
        
        with open(audio_path, 'rb') as f:
            audio_data = f.read()
        
        # Clean up
        try:
            os.remove(audio_path)
        except:
            pass
        
        return Response(content=audio_data, media_type="audio/wav")
        
    except subprocess.TimeoutExpired:
        return HTTPException(status_code=500, detail="Kokoro generation timeout")
    except Exception as e:
        return HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    return {"status": "ok", "engine": "kokoro"}

@app.get("/v1/models")
async def models():
    return {
        "object": "list",
        "data": [{"id": "kokoro-tts", "object": "model", "created": 1234567890, "owned_by": "local"}]
    }

if __name__ == "__main__":
    print("Starting Kokoro TTS Server on port 18800")
    uvicorn.run(app, host="0.0.0.0", port=18800, log_level="warning")