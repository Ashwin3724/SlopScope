# SlopScope Audit Notes

## Purpose
Educational local detector for statistical / linguistic markers commonly associated with AI-generated text. Not a production authorship oracle.

## Design choices
- Pure heuristics, zero model downloads, runs fully offline after install.
- Explainable signals only — every score has a short natural-language reason.
- Length-aware vocabulary and hapax expectations (short text is not automatically treated as “human”).
- Stock-phrase signal is the strongest single feature; when density is high it receives an extra boost in the overall score.
- Absence of stock phrases mildly pulls the score toward human.
- Conservative labeling: “Likely AI” only above a relatively high threshold (~66).
- Explicit short-text warnings.

## Known weaknesses
1. Easily defeated by light rewriting or humanizer tools.
2. Formal human writing (reports, legal, technical) can trigger elevated scores via uniformity and formality signals.
3. Stock-phrase list is English-centric and will drift as model style changes.
4. No calibration on a large held-out corpus; thresholds are hand-tuned against typical samples.
5. Sentence splitting is regex-based and imperfect on dialogue or lists.
6. Vocabulary / hapax signals are relatively weak discriminators on short-to-medium text; phrase density and formality carry more of the load.

## Threat model
Anyone who wants a wrong answer can obtain one. The tool is intended for curiosity, teaching, and quick self-checks — not for grading, hiring, or legal decisions.

## Dependencies
fastapi, uvicorn, pydantic. No torch / transformers.
