"""
Optional neural AI-text detector via Hugging Face transformers.
Falls back gracefully if transformers/torch are not installed.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

DEFAULT_MODELS = [
    "fakespot-ai/roberta-base-ai-text-detection-v1",
    "Hello-SimpleAI/chatgpt-detector-roberta",
    "openai-community/roberta-base-openai-detector",
]

_pipe = None
_pipe_name: Optional[str] = None
_available: Optional[bool] = None


def neural_available() -> bool:
    global _available
    if _available is not None:
        return _available
    try:
        import transformers  # noqa: F401
        import torch  # noqa: F401
        _available = True
    except Exception:
        _available = False
    return _available


def list_models() -> List[str]:
    return list(DEFAULT_MODELS)


def _load(model_id: str):
    global _pipe, _pipe_name
    if _pipe is not None and _pipe_name == model_id:
        return _pipe
    from transformers import pipeline
    _pipe = pipeline(
        "text-classification",
        model=model_id,
        truncation=True,
        max_length=512,
    )
    _pipe_name = model_id
    return _pipe


def _score_from_output(out: List[Dict[str, Any]]) -> Dict[str, Any]:
    if not out:
        return {"ai_score": 50.0, "raw": out, "label": "unknown"}
    item = out[0]
    label = str(item.get("label", "")).lower()
    score = float(item.get("score", 0.5))

    human_like = ("real", "human", "authentic", "original")
    if any(h in label for h in human_like):
        if "human" in label or "real" in label:
            ai_prob = 1.0 - score
        else:
            ai_prob = score
    elif any(a in label for a in ("fake", "ai", "chatgpt", "generated", "machine", "gpt")):
        ai_prob = score
    elif label in ("label_1", "1"):
        ai_prob = score
    elif label in ("label_0", "0"):
        ai_prob = 1.0 - score
    else:
        ai_prob = score

    ai_score = round(max(0.0, min(100.0, ai_prob * 100)), 1)
    return {
        "ai_score": ai_score,
        "raw_label": item.get("label"),
        "raw_score": round(score, 4),
        "label": "AI-leaning" if ai_score >= 55 else "Human-leaning" if ai_score <= 40 else "Uncertain",
    }


def analyze_neural(text: str, model_id: Optional[str] = None) -> Dict[str, Any]:
    if not neural_available():
        return {
            "available": False,
            "error": "transformers/torch not installed. pip install transformers torch",
        }
    mid = model_id or DEFAULT_MODELS[0]
    try:
        pipe = _load(mid)
        out = pipe(text[:4000])
        parsed = _score_from_output(out)
        return {
            "available": True,
            "model": mid,
            "ai_score": parsed["ai_score"],
            "label": parsed["label"],
            "raw_label": parsed["raw_label"],
            "raw_score": parsed["raw_score"],
        }
    except Exception as e:
        return {
            "available": False,
            "model": mid,
            "error": str(e)[:300],
        }
