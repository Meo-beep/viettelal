import os
from typing import Optional
import requests
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel, Field

VIETTEL_TTS_URL = "https://viettelai.vn/tts/speech_synthesis"
DEFAULT_VOICE = os.getenv("VIETTEL_TTS_VOICE", "hn-quynhanh")
DEFAULT_SPEED = float(os.getenv("VIETTEL_TTS_SPEED", "1.0"))

app = FastAPI(
    title="Lili Viettel TTS Backend",
    version="1.0.0",
    description="Backend FastAPI cho chatbot Lili sử dụng Viettel AI TTS",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TTSRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=2000)
    voice: Optional[str] = Field(default=None)
    speed: Optional[float] = Field(default=None, ge=0.8, le=1.2)
    tts_return_option: int = Field(default=3)
    without_filter: bool = Field(default=False)


def _synthesize_viettel(
    text: str,
    voice: Optional[str] = None,
    speed: Optional[float] = None,
    tts_return_option: int = 3,
    without_filter: bool = False,
) -> bytes:
    token = os.getenv("VIETTEL_TTS_TOKEN", "").strip()
    if not token:
        raise HTTPException(
            status_code=500,
            detail="Missing VIETTEL_TTS_TOKEN environment variable on server.",
        )

    clean_text = text.strip()
    if not clean_text:
        raise HTTPException(status_code=400, detail="Text cannot be empty.")

    selected_voice = (voice or DEFAULT_VOICE).strip()
    selected_speed = speed if speed is not None else DEFAULT_SPEED

    payload = {
        "text": clean_text,
        "voice": selected_voice,
        "speed": selected_speed,
        "tts_return_option": tts_return_option,
        "token": token,
        "without_filter": without_filter,
    }
    headers = {
        "accept": "*/*",
        "Content-Type": "application/json",
    }

    try:
        resp = requests.post(
            VIETTEL_TTS_URL,
            json=payload,
            headers=headers,
            timeout=30,
        )
    except requests.RequestException as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Failed to connect to Viettel AI TTS: {exc}",
        ) from exc

    if resp.status_code != 200:
        raise HTTPException(
            status_code=resp.status_code,
            detail=f"Viettel AI TTS error: {resp.text}",
        )

    content_type = resp.headers.get("Content-Type", "")
    if "application/json" in content_type:
        raise HTTPException(
            status_code=502,
            detail=f"Unexpected JSON response from Viettel AI TTS: {resp.text}",
        )

    return resp.content


@app.get("/")
def root():
    return {
        "service": "Lili Viettel TTS Backend",
        "status": "running",
        "default_voice": DEFAULT_VOICE,
        "default_speed": DEFAULT_SPEED,
        "token_configured": bool(os.getenv("VIETTEL_TTS_TOKEN", "").strip()),
    }


@app.get("/health")
def health():
    return {
        "status": "ok",
        "configured": bool(os.getenv("VIETTEL_TTS_TOKEN", "").strip()),
        "voice": DEFAULT_VOICE,
    }


@app.post("/tts")
def tts_post(req: TTSRequest):
    audio_bytes = _synthesize_viettel(
        text=req.text,
        voice=req.voice,
        speed=req.speed,
        tts_return_option=req.tts_return_option,
        without_filter=req.without_filter,
    )
    return Response(content=audio_bytes, media_type="audio/mpeg")


@app.get("/tts")
def tts_get(
    text: str = Query(..., min_length=1, max_length=2000),
    voice: Optional[str] = Query(default=None),
    speed: Optional[float] = Query(default=None, ge=0.8, le=1.2),
):
    audio_bytes = _synthesize_viettel(
        text=text,
        voice=voice,
        speed=speed,
    )
    return Response(content=audio_bytes, media_type="audio/mpeg")
