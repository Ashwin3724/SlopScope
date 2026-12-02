# SlopScope Audit Notes

## Purpose
Educational local detector for statistical / linguistic markers commonly associated with AI-generated text. Not a production authorship oracle.

## Design choices
- Pure heuristics, zero model downloads, runs fully offline after install.
- Explainable signals only — every score has a short natural-language reason.
- Conservative labeling: “Likely AI” only above a relatively high threshold.
- Explicit short-text warnings.

## Known weaknesses
1. Easily defeated by light rewriting or humanizer tools.
2. Formal human writing (reports, legal, technical) can trigger high scores.
3. Stock-phrase list is English-centric and will drift as model style changes.
4. No calibration on a large held-out corpus; thresholds are hand-tuned.
5. Sentence splitting is regex-based and imperfect on dialogue or lists.

## Threat model
Anyone who wants a wrong answer can obtain one. The tool is intended for curiosity, teaching, and quick self-checks — not for grading, hiring, or legal decisions.

## Dependencies
fastapi, uvicorn, pydantic. No torch / transformers.
