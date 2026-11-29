"""Lightweight language/script heuristics for the prototype.

This is not a full language-identification model. It is used to communicate model
coverage honestly and to select conservative handling for Devanagari messages.
"""
import re

DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
ROMAN_NEPALI_WORDS = {
    "tapai", "tapaiko", "tapailai", "khata", "bato", "bhayo", "bhayeko",
    "hunecha", "hunchha", "hunuhuncha", "garnuhos", "garnuhuncha", "garna",
    "pathaunuhos", "pathaunu", "nadinuhos", "kasailai", "chha", "cha",
    "rupaiya", "inam", "badhai", "sanchai", "jamma", "nikasi",
    "turuntai", "aajai", "bholi", "nagarikta", "nagarikataa", "band",
}
WORD_RE = re.compile(r"[A-Za-z]+")


def detect_language(text: str) -> str:
    """Return a user-facing heuristic label, not a guaranteed language ID."""
    text = text or ""
    has_devanagari = bool(DEVANAGARI_RE.search(text))
    latin_words = {w.lower() for w in WORD_RE.findall(text)}
    has_roman_nepali = len(latin_words & ROMAN_NEPALI_WORDS) >= 1
    has_latin = bool(latin_words)

    if has_devanagari and has_latin:
        return "Mixed Nepali / English"
    if has_devanagari:
        return "Nepali (Devanagari)"
    if has_roman_nepali:
        return "Nepali (Romanized)"
    if has_latin:
        return "English / Latin-script"
    return "Unknown"


def needs_manual_review(language: str) -> bool:
    """Current text model has no Devanagari training examples."""
    return language in {"Nepali (Devanagari)", "Mixed Nepali / English"}
