"""
Statistical + linguistic heuristics for AI-generated text ("slop") detection.
No external models required. Explainable signals only.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, field
from typing import List


# Common AI-favored phrases / constructions (case-insensitive).
AI_PHRASES = [
    r"\bdelve(?:s|d)? into\b",
    r"\bin today's (?:fast-paced|digital|ever-evolving|rapidly changing)\b",
    r"\bit'?s important to note\b",
    r"\bit is important to (?:note|recognize|understand|consider)\b",
    r"\bin conclusion\b",
    r"\bin summary\b",
    r"\bas an ai\b",
    r"\bas a language model\b",
    r"\bnavigat(?:e|ing) the complexities\b",
    r"\bin the realm of\b",
    r"\ba testament to\b",
    r"\bplays? a crucial role\b",
    r"\blet'?s (?:explore|dive|delve)\b",
    r"\bin this (?:article|section|post)\b",
    r"\bmoving forward\b",
    r"\bat the end of the day\b",
    r"\bgame[- ]changer\b",
    r"\bparadigm shift\b",
    r"\bunlock(?:s|ing)? the potential\b",
    r"\bempower(?:s|ing)?\b",
    r"\bfoster(?:s|ing)? (?:innovation|collaboration|synergy|growth)\b",
    r"\bin an ever-evolving\b",
    r"\bin today'?s world\b",
    r"\bthe landscape of\b",
    r"\ba multifaceted\b",
    r"\bintricate (?:web|tapestry|landscape)\b",
    r"\bpivotal role\b",
    r"\bunderscore(?:s|d)? the importance\b",
    r"\bin light of\b",
    r"\ba comprehensive (?:approach|overview|understanding)\b",
    r"\bstreamline(?:s|d)?\b",
    r"\bleverage(?:s|d)?\b",
    r"\bsynergy\b",
    r"\bholistic\b",
    r"\brobust\b",
    r"\bseamless(?:ly)?\b",
    r"\bcutting[- ]edge\b",
    r"\bstate[- ]of[- ]the[- ]art\b",
    r"\btransformative\b",
    r"\bgroundbreaking\b",
    r"\binvaluable\b",
    r"\bmyriad\b",
    r"\bplethora\b",
    r"\butilize(?:s|d)?\b",
    r"\bfacilitate(?:s|d)?\b",
    r"\benhance(?:s|d)?\b",
    r"\boptimize(?:s|d)?\b",
    r"\bharness(?:es|ed|ing)?\b",
    r"\bpivotal\b",
    r"\bcrucial\b",
    r"\bessential\b",
    r"\bsignificant(?:ly)?\b",
    r"\bmoreover\b",
    r"\bfurthermore\b",
    r"\badditionally\b",
    r"\bconsequently\b",
    r"\bthus\b",
    r"\bhence\b",
    r"\bin order to\b",
    r"\bwith regard to\b",
    r"\bin terms of\b",
    r"\ba wide range of\b",
    r"\ba variety of\b",
    r"\bit is worth (?:noting|mentioning)\b",
    r"\bone cannot (?:overstate|underestimate)\b",
    r"\bthe importance of\b",
    r"\bplays? an? (?:important|vital|key|essential) role\b",
    r"\bdata-driven\b",
    r"\bforward-thinking\b",
    r"\bsustainable growth\b",
    r"\bcompetitive advantage\b",
    r"\bin today's (?:society|economy|environment)\b",
    r"\bthe digital age\b",
    r"\ba key factor\b",
    r"\bit is evident that\b",
    r"\ba growing number of\b",
    r"\bin recent years\b",
    r"\bas we (?:move|look) forward\b",
    r"\bthe future of\b",
    r"\bpaving the way\b",
    r"\ba new era of\b",
]

AI_PHRASE_RE = re.compile("|".join(AI_PHRASES), re.IGNORECASE)

TRANSITION_WORDS = {
    "moreover", "furthermore", "additionally", "consequently", "therefore",
    "thus", "hence", "nonetheless", "nevertheless", "however", "although",
    "whereas", "meanwhile", "subsequently", "ultimately", "notably",
    "importantly", "significantly", "particularly", "especially",
    "overall", "indeed", "certainly", "arguably", "essentially",
    "accordingly", "likewise", "similarly", "conversely",
}


@dataclass
class Signal:
    name: str
    score: float
    weight: float
    explanation: str


@dataclass
class DetectionResult:
    overall_score: float
    label: str
    confidence: str
    signals: List[Signal] = field(default_factory=list)
    word_count: int = 0
    sentence_count: int = 0
    notes: List[str] = field(default_factory=list)


def _sentences(text: str) -> List[str]:
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p.strip() for p in parts if len(p.strip()) > 5]


def _words(text: str) -> List[str]:
    return re.findall(r"[a-zA-Z']+", text.lower())


def _clamp(x: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return max(lo, min(hi, x))


def signal_burstiness(sentences: List[str]) -> Signal:
    if len(sentences) < 3:
        return Signal("Burstiness", 50.0, 1.25, "Too few sentences to measure variance.")
    lengths = [len(s.split()) for s in sentences]
    mean = sum(lengths) / len(lengths)
    if mean < 1e-6:
        return Signal("Burstiness", 50.0, 1.25, "Could not compute sentence lengths.")
    variance = sum((x - mean) ** 2 for x in lengths) / len(lengths)
    std = math.sqrt(variance)
    cv = std / mean
    if cv < 0.20:
        score = 92
    elif cv < 0.28:
        score = 80
    elif cv < 0.36:
        score = 64
    elif cv < 0.46:
        score = 42
    elif cv < 0.58:
        score = 26
    else:
        score = 12
    return Signal("Burstiness", float(score), 1.35, f"Sentence-length CV={cv:.2f} (std={std:.1f}, mean={mean:.1f}); low variation leans AI.")


def signal_vocab_richness(words: List[str]) -> Signal:
    n = len(words)
    if n < 30:
        return Signal("Vocabulary richness", 45.0, 0.9, "Text too short for reliable TTR.")
    unique = len(set(words))
    ttr = unique / n
    if n <= 60:
        expected = 0.72
    elif n <= 100:
        expected = 0.62
    elif n <= 180:
        expected = 0.52
    elif n <= 300:
        expected = 0.45
    else:
        expected = 0.40
    deficit = expected - ttr
    if deficit > 0.25:
        score = 85
    elif deficit > 0.15:
        score = 68
    elif deficit > 0.08:
        score = 50
    elif deficit > 0.02:
        score = 35
    else:
        score = 20
    return Signal("Vocabulary richness", float(score), 0.95, f"TTR={ttr:.2f} ({unique} unique / {n} words); expected\u2248{expected:.2f} for this length.")


def signal_hapax(words: List[str]) -> Signal:
    n = len(words)
    if n < 40:
        return Signal("Hapax ratio", 45.0, 0.75, "Too short for hapax analysis.")
    counts = Counter(words)
    hapax = sum(1 for c in counts.values() if c == 1)
    ratio = hapax / n
    if n <= 70:
        expected = 0.60
    elif n <= 120:
        expected = 0.50
    elif n <= 200:
        expected = 0.42
    else:
        expected = 0.35
    deficit = expected - ratio
    if deficit > 0.22:
        score = 80
    elif deficit > 0.12:
        score = 62
    elif deficit > 0.05:
        score = 45
    elif deficit > -0.05:
        score = 30
    else:
        score = 18
    return Signal("Hapax ratio", float(score), 0.8, f"Hapax ratio={ratio:.2f} (expected\u2248{expected:.2f}); lower often correlates with AI.")


def signal_ai_phrases(text: str, words: List[str]) -> Signal:
    matches = AI_PHRASE_RE.findall(text)
    count = len(matches)
    n = max(len(words), 1)
    density = (count / n) * 100
    if count == 0:
        score = 6
        expl = "No common AI stock phrases detected."
    elif count == 1:
        score = 40
        expl = f"1 stock phrase found: \u201c{matches[0]}\u201d."
    elif count == 2:
        score = 60
        expl = "2 stock phrases found."
    elif count <= 4:
        score = 78
        expl = f"{count} stock phrases found."
    elif count <= 7:
        score = 90
        expl = f"{count} stock phrases found (strong AI signal)."
    else:
        score = 97
        expl = f"{count} stock phrases found (very strong AI signal)."
    if density >= 10:
        score = min(100, score + 6)
        expl += f" Density {density:.1f}/100 words."
    elif density >= 6:
        score = min(100, score + 3)
    return Signal("AI stock phrases", float(score), 1.9, expl)


def signal_readability_uniformity(sentences: List[str]) -> Signal:
    if len(sentences) < 4:
        return Signal("Readability uniformity", 48.0, 0.8, "Too few sentences.")
    avgs = []
    for s in sentences:
        ws = s.split()
        if ws:
            avgs.append(sum(len(w) for w in ws) / len(ws))
    if len(avgs) < 3:
        return Signal("Readability uniformity", 48.0, 0.8, "Insufficient data.")
    mean = sum(avgs) / len(avgs)
    var = sum((x - mean) ** 2 for x in avgs) / len(avgs)
    std = math.sqrt(var)
    if std < 0.20:
        score = 82
    elif std < 0.32:
        score = 65
    elif std < 0.48:
        score = 42
    elif std < 0.68:
        score = 26
    else:
        score = 14
    return Signal("Readability uniformity", float(score), 0.85, f"Avg word-length std={std:.2f} (very low = uniform style).")


def signal_repetition(words: List[str]) -> Signal:
    if len(words) < 30:
        return Signal("Repetition", 38.0, 0.7, "Too short.")
    bigrams = list(zip(words, words[1:]))
    if not bigrams:
        return Signal("Repetition", 38.0, 0.7, "No bigrams.")
    counts = Counter(bigrams)
    most = counts.most_common(1)[0][1]
    ratio = most / len(bigrams)
    diversity = len(counts) / len(bigrams)
    if ratio > 0.07 or diversity < 0.55:
        score = 85
    elif ratio > 0.045 or diversity < 0.70:
        score = 65
    elif ratio > 0.03 or diversity < 0.82:
        score = 45
    elif ratio > 0.02:
        score = 28
    else:
        score = 16
    return Signal("Repetition", float(score), 0.75, f"Top bigram \u00d7{most} (ratio {ratio:.3f}); bigram diversity={diversity:.2f}.")


def signal_formality(words: List[str], text: str) -> Signal:
    if len(words) < 35:
        return Signal("Formality markers", 48.0, 1.05, "Too short for formality analysis.")
    trans_count = sum(1 for w in words if w in TRANSITION_WORDS)
    trans_density = (trans_count / len(words)) * 100
    contractions = len(re.findall(
        r"\b(?:I'm|I've|I'd|I'll|don't|doesn't|didn't|can't|couldn't|wouldn't|"
        r"shouldn't|isn't|aren't|wasn't|weren't|it's|that's|there's|here's|"
        r"what's|who's|they're|we're|you're|let's|won't|haven't|hasn't|hadn't)\b",
        text, re.IGNORECASE,
    ))
    contr_density = (contractions / len(words)) * 100
    i_count = sum(1 for w in words if w in ("i", "me", "my", "mine", "myself"))
    i_density = (i_count / len(words)) * 100
    score = 32.0
    if trans_density >= 3.0:
        score += 30
    elif trans_density >= 1.5:
        score += 18
    elif trans_density >= 0.8:
        score += 9
    if contr_density < 0.2:
        score += 24
    elif contr_density < 0.6:
        score += 12
    else:
        score -= 14
    if i_density < 0.3 and len(words) > 55:
        score += 12
    elif i_density >= 2.5:
        score -= 10
    score = _clamp(score)
    return Signal("Formality markers", float(score), 1.2, f"formal-transition density={trans_density:.1f}/100w; contractions={contr_density:.1f}/100w.")


def analyze(text: str) -> DetectionResult:
    text = (text or "").strip()
    words = _words(text)
    sentences = _sentences(text)
    wc = len(words)
    sc = len(sentences)
    notes = []
    if wc < 40:
        notes.append("Text is short (<40 words). Scores are unreliable.")
    if wc < 80:
        notes.append("Prefer \u226580\u2013150 words for more stable signals.")
    signals = [
        signal_burstiness(sentences),
        signal_vocab_richness(words),
        signal_hapax(words),
        signal_ai_phrases(text, words),
        signal_readability_uniformity(sentences),
        signal_repetition(words),
        signal_formality(words, text),
    ]
    total_w = sum(s.weight for s in signals)
    overall = sum(s.score * s.weight for s in signals) / total_w if total_w else 50.0
    phrase_sig = next(s for s in signals if s.name == "AI stock phrases")
    if phrase_sig.score >= 90:
        overall = overall * 0.68 + phrase_sig.score * 0.32
    elif phrase_sig.score >= 75:
        overall = overall * 0.80 + phrase_sig.score * 0.20
    elif phrase_sig.score <= 15:
        overall = overall * 0.90 + 20 * 0.10
    if wc < 50:
        overall = overall * 0.88 + 48 * 0.12
    overall = round(_clamp(overall), 1)
    if overall >= 66:
        label = "Likely AI-generated (slop)"
        confidence = "High" if overall >= 78 else "Medium"
    elif overall >= 50:
        label = "Possibly AI-generated"
        confidence = "Medium"
    elif overall >= 36:
        label = "Uncertain / mixed signals"
        confidence = "Low"
    else:
        label = "Likely human-written"
        confidence = "Medium" if overall < 26 else "Low"
    if wc < 50:
        confidence = "Very low (short text)"
    return DetectionResult(
        overall_score=overall,
        label=label,
        confidence=confidence,
        signals=signals,
        word_count=wc,
        sentence_count=sc,
        notes=notes,
    )
