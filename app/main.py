"""
SlopScope – local AI-slop detector API + static UI.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .detector import analyze, result_to_dict
from . import neural

app = FastAPI(
    title="SlopScope",
    description="Local statistical (+ optional neural) detector for AI-generated text.",
    version="0.2.0",
)

STATIC = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=STATIC), name="static")


class AnalyzeRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=50_000)
    use_neural: bool = False
    neural_model: Optional[str] = None


class CompareRequest(BaseModel):
    text_a: str = Field(..., min_length=1, max_length=50_000)
    text_b: str = Field(..., min_length=1, max_length=50_000)
    use_neural: bool = False


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "version": "0.2.0",
        "neural_available": neural.neural_available(),
    }


@app.get("/api/models")
def models():
    return {
        "neural_available": neural.neural_available(),
        "models": neural.list_models() if neural.neural_available() else [],
    }


@app.post("/api/analyze")
def api_analyze(body: AnalyzeRequest):
    result = analyze(body.text)
    data = result_to_dict(result)

    if body.use_neural and neural.neural_available():
        n = neural.analyze_neural(body.text, body.neural_model)
        data["neural"] = n
        if n.get("available") and "ai_score" in n:
            blended = round(result.overall_score * 0.55 + n["ai_score"] * 0.45, 1)
            data["blended_score"] = blended
            data["backend"] = "heuristics+neural"
            if blended >= 66:
                data["label"] = "Likely AI-generated (slop)"
                data["confidence"] = "High" if blended >= 78 else "Medium"
            elif blended >= 50:
                data["label"] = "Possibly AI-generated"
                data["confidence"] = "Medium"
            elif blended >= 36:
                data["label"] = "Uncertain / mixed signals"
                data["confidence"] = "Low"
            else:
                data["label"] = "Likely human-written"
                data["confidence"] = "Medium" if blended < 26 else "Low"
            data["overall_score"] = blended
    elif body.use_neural:
        data["neural"] = {
            "available": False,
            "error": "Neural backend not installed. pip install transformers torch",
        }

    return data


@app.post("/api/compare")
def api_compare(body: CompareRequest):
    a = result_to_dict(analyze(body.text_a))
    b = result_to_dict(analyze(body.text_b))
    if body.use_neural and neural.neural_available():
        na = neural.analyze_neural(body.text_a)
        nb = neural.analyze_neural(body.text_b)
        a["neural"] = na
        b["neural"] = nb
    return {"a": a, "b": b, "delta": round(a["overall_score"] - b["overall_score"], 1)}
