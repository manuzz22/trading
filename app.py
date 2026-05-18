"""
SIGNAL DECK FUTURES — FastAPI web app

A minimal HTTP wrapper around the OpenAI Responses API that injects the
SIGNAL DECK FUTURES system prompt and enables the built-in `web_search` tool
so the model can pull live ES/MES data on every request.

Run locally:
    pip install -r requirements.txt
    cp .env.example .env  # then fill in OPENAI_API_KEY
    uvicorn app:app --reload --port 8000

Then open http://localhost:8000
"""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from openai import OpenAI
from pydantic import BaseModel, Field

load_dotenv()

# --- Config -----------------------------------------------------------------

ROOT = Path(__file__).parent
SYSTEM_PROMPT_PATH = ROOT / "prompts" / "system_prompt.md"
STATIC_DIR = ROOT / "static"

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
# gpt-4.1, gpt-4o, and gpt-5 families all support the Responses API + web_search tool.
MODEL = os.getenv("SIGNAL_DECK_MODEL", "gpt-4.1")

if not SYSTEM_PROMPT_PATH.exists():
    raise FileNotFoundError(f"System prompt not found at {SYSTEM_PROMPT_PATH}")

SYSTEM_PROMPT = SYSTEM_PROMPT_PATH.read_text(encoding="utf-8")

# Lazy client so the module imports cleanly without an API key (e.g. for tests).
_client: OpenAI | None = None


def get_client() -> OpenAI:
    global _client
    if _client is None:
        if not OPENAI_API_KEY:
            raise RuntimeError(
                "OPENAI_API_KEY is not set. Copy .env.example to .env and add your key."
            )
        _client = OpenAI(api_key=OPENAI_API_KEY)
    return _client


# --- API --------------------------------------------------------------------

app = FastAPI(title="SIGNAL DECK FUTURES", version="0.1.0")

# Serve the simple HTML UI.
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


class SignalRequest(BaseModel):
    instrument: str = Field(
        default="MES",
        description="Instrument to analyze (MES, ES, or freeform like 'NQ', 'CL').",
    )
    user_question: str = Field(
        default="Run the full 6-step analysis and give me today's signal.",
        description="Optional extra context — e.g. 'I'm long 1 MES @ 5800, what's my exit plan?'",
    )


class SignalResponse(BaseModel):
    signal: str
    model: str
    sources: list[str] = []


@app.get("/")
def index() -> FileResponse:
    return FileResponse(str(STATIC_DIR / "index.html"))


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "model": MODEL, "key_configured": bool(OPENAI_API_KEY)}


@app.post("/api/signal", response_model=SignalResponse)
def generate_signal(req: SignalRequest) -> SignalResponse:
    """Generate a SIGNAL DECK FUTURES analysis with live web search."""
    client = get_client()

    user_message = (
        f"Instrument: {req.instrument}\n\n"
        f"User question: {req.user_question}\n\n"
        "Execute the full 6-step analysis framework now. "
        "Use web_search for every data point. Output the signal in the exact format "
        "specified in the system prompt."
    )

    try:
        response = client.responses.create(
            model=MODEL,
            instructions=SYSTEM_PROMPT,
            input=user_message,
            tools=[{"type": "web_search"}],
        )
    except Exception as exc:  # noqa: BLE001 — surface the OpenAI error to the client
        raise HTTPException(status_code=502, detail=f"OpenAI error: {exc}") from exc

    # Best-effort source extraction from web_search tool calls.
    sources: list[str] = []
    for item in getattr(response, "output", []) or []:
        for content in getattr(item, "content", None) or []:
            for ann in getattr(content, "annotations", None) or []:
                url = getattr(ann, "url", None)
                if url and url not in sources:
                    sources.append(url)

    return SignalResponse(
        signal=response.output_text,
        model=MODEL,
        sources=sources,
    )
