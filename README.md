# SlopScope — AI Slop Detector

![SlopScope preview](docs/screenshot.png)

A **local, offline** statistical detector for AI-generated text (“slop”). Paste any text and get an explainable score plus a breakdown of linguistic signals. No API keys, no cloud, no model downloads.

This is an educational tool. It is **not** reliable enough to accuse anyone of using AI.

## Start on Windows

Install Python 3.11–3.13 and add it to PATH. Extract the ZIP. In the `SlopScope` folder, click the File Explorer address bar, type `cmd` and press Enter. Run:

```cmd
python run.py
```

If needed, use `py run.py`. First run creates a virtual environment and installs packages. Visit http://127.0.0.1:8040/. Keep the terminal open; Ctrl+C stops the app. On macOS/Linux run `python3 run.py`. Port conflict? `set PORT=8041` then `python run.py`.

## What it measures

Six lightweight heuristics (no neural nets):

| Signal | What it looks for |
|--------|-------------------|
| **Burstiness** | Variance in sentence length. AI text is often unusually uniform. |
| **Vocabulary richness** | Type-token ratio. Lower can indicate repetitive generation. |
| **Hapax ratio** | Share of words that appear only once. |
| **AI stock phrases** | Common phrases (“delve into”, “in today’s fast-paced…”, “paradigm shift”, etc.). |
| **Readability uniformity** | Consistency of average word length across sentences. |
| **Repetition** | Over-used bigrams. |

Scores are weighted and combined into a 0–100 overall number. Higher = more AI-like under these heuristics.

## Limitations (read this)

- Short text (< ~80 words) produces noisy, unreliable scores.
- Heavy human editing or “humanizer” tools can defeat these signals.
- Human writing that is formal, repetitive, or formulaic can score high.
- These are **statistical proxies**, not proof of authorship.
- Commercial detectors (GPTZero, Originality, Turnitin, etc.) use large trained classifiers and still make mistakes in both directions. This tool is simpler and more transparent, not more accurate.

Use the score as a rough signal, not a verdict.

## Code and testing

- `app/detector.py` — all heuristics and scoring
- `app/main.py` — FastAPI endpoints
- `app/static/` — single-page UI

```cmd
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe -m pytest -q
```

On macOS/Linux use `.venv/bin/python`.

## License

MIT for project code. Dependencies have their own licenses.
