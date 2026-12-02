"""
SlopScope – local AI-slop detector API + static UI.
"""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .detector import analyze

app = FastAPI(
    title="SlopScope",
    description="Local statistical detector for AI-generated text (educational).",
    version="0.1.0",
)

STATIC = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=STATIC), name="static")


class AnalyzeRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=50_000)


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


@app.post("/api/analyze")
def api_analyze(body: AnalyzeRequest):
    result = analyze(body.text)
    return {
        "overall_score": result.overall_score,
        "label": result.label,
        "confidence": result.confidence,
        "word_count": result.word_count,
        "sentence_count": result.sentence_count,
        "notes": result.notes,
        "signals": [
            {
                "name": s.name,
                "score": round(s.score, 1),
                "weight": s.weight,
                "explanation": s.explanation,
            }
            for s in result.signals
        ],
    }


@app.get("/api/health")
def health():
    return {"status": "ok"}
