import asyncio
import base64
import binascii
import os
import secrets
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from openai import OpenAI
from pydantic import BaseModel, Field

app = FastAPI(title="Stitch Vision API", version="0.1.0")
bearer = HTTPBearer(auto_error=False)

MAX_IMAGE_BYTES = 8 * 1024 * 1024
ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "image/webp"}


class AnalyzeRequest(BaseModel):
    prompt: str = Field(default="Describe the main things visible in this image.", min_length=1, max_length=2000)
    image_base64: str = Field(min_length=16, max_length=12_000_000)
    mime_type: Literal["image/jpeg", "image/png", "image/webp"] = "image/jpeg"
    session_id: str | None = Field(default=None, max_length=128)


class AnalyzeResponse(BaseModel):
    answer: str
    response_id: str


def require_app_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> None:
    expected = os.getenv("APP_API_TOKEN", "")
    if not expected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Server is not configured: APP_API_TOKEN is missing.",
        )
    supplied = credentials.credentials if credentials else ""
    if not secrets.compare_digest(supplied, expected):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing app token.",
            headers={"WWW-Authenticate": "Bearer"},
        )


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "stitch-vision-api"}


@app.post("/v1/analyze", response_model=AnalyzeResponse, dependencies=[Depends(require_app_token)])
async def analyze_image(body: AnalyzeRequest) -> AnalyzeResponse:
    if body.mime_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(status_code=415, detail="Unsupported image type.")

    try:
        image_bytes = base64.b64decode(body.image_base64, validate=True)
    except (binascii.Error, ValueError):
        raise HTTPException(status_code=400, detail="image_base64 must be valid base64.")

    if not image_bytes:
        raise HTTPException(status_code=400, detail="Image is empty.")
    if len(image_bytes) > MAX_IMAGE_BYTES:
        raise HTTPException(status_code=413, detail="Image exceeds the 8 MB limit.")

    api_key = os.getenv("OPENAI_API_KEY", "")
    model = os.getenv("OPENAI_VISION_MODEL", "")
    if not api_key or not model:
        raise HTTPException(
            status_code=503,
            detail="Server is not configured: set OPENAI_API_KEY and OPENAI_VISION_MODEL.",
        )

    data_url = f"data:{body.mime_type};base64,{body.image_base64}"
    client = OpenAI(api_key=api_key)

    try:
        response = await asyncio.to_thread(
            client.responses.create,
            model=model,
            instructions=(
                "You are Stitch Vision, a concise visual assistant. "
                "Describe only what is supported by the image. "
                "Clearly state uncertainty; do not infer identity or hidden facts. "
                "For text in the image, transcribe only what is legible."
            ),
            input=[
                {
                    "role": "user",
                    "content": [
                        {"type": "input_text", "text": body.prompt},
                        {"type": "input_image", "image_url": data_url, "detail": "high"},
                    ],
                }
            ],
            max_output_tokens=400,
        )
    except Exception as exc:
        # Do not expose provider details or credentials to the client.
        raise HTTPException(status_code=502, detail="Vision provider request failed.") from exc

    answer = (response.output_text or "").strip()
    if not answer:
        raise HTTPException(status_code=502, detail="Vision provider returned an empty answer.")

    return AnalyzeResponse(answer=answer, response_id=response.id)
