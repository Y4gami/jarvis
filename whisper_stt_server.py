#!/usr/bin/env python3
"""
Whisper STT Server - OpenAI-compatible STT endpoint using Whisper
"""
import os
import subprocess
import tempfile
import uuid
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import uvicorn

app = FastAPI(title="Whisper STT Server")

WHISPER_MODEL = "medium"  # Options: tiny, base, small, medium, large

class TranscriptRequest(BaseModel):
    model: str = "whisper-1"
    language: str = "es"
    prompt: str = ""

@app.post("/v1/audio/transcriptions")
async def transcribe_audio(
    file: UploadFile = File(...),
    model: str = "whisper-1",
    language: str = "es",
    prompt: str = ""
):
    try:
        # Save uploaded audio to temp file
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
            tmp_path = tmp.name
            content = await file.read()
            tmp.write(content)
        
        # Run whisper
        cmd = [
            "whisper",
            tmp_path,
            "--model", WHISPER_MODEL,
            "--language", language,
            "--output_format", "txt",
            "--task", "transcribe"
        ]
        
        if prompt:
            cmd.extend(["--initial_prompt", prompt])
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120
        )
        
        # Clean up temp file
        try:
            os.remove(tmp_path)
        except:
            pass
        
        if result.returncode != 0:
            return HTTPException(status_code=500, detail=f"Whisper error: {result.stderr}")
        
        text = result.stdout.strip()
        
        return JSONResponse({
            "text": text,
            "model": f"whisper-1",
            "language": language
        })
        
    except subprocess.TimeoutExpired:
        return HTTPException(status_code=500, detail="Whisper transcription timeout")
    except Exception as e:
        return HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    return {"status": "ok", "engine": "whisper"}

@app.get("/v1/models")
async def models():
    return {
        "object": "list",
        "data": [{"id": "whisper-1", "object": "model", "created": 1234567890, "owned_by": "openai"}]
    }

if __name__ == "__main__":
    print("Starting Whisper STT Server on port 18801")
    uvicorn.run(app, host="0.0.0.0", port=18801, log_level="warning")