"""Text cleaning, URL extraction and style features."""
import re

URL_RE = re.compile(r"(?:https?://|www\.)[^\s<>\"']+|\b(?:bit\.ly|tinyurl\.com|t\.co|is\.gd|cutt\.ly|rb\.gy)/[^\s<>\"']+", re.I)
PHONE_RE = re.compile(r"(?<!\d)(?:\+?977[-\s]?)?(?:98|97|96)\d{8}(?!\d)")
DIGITS_RE = re.compile(r"\d+")


def extract_urls(text: str):
    """Return URLs with common trailing punctuation removed."""
    return [u.rstrip(".,);:!?।") for u in URL_RE.findall(text or "")]


def style_features(text: str) -> dict:
    """Signals that cleaning would destroy. Measure on raw text."""
    text = text or ""
    letters = [c for c in text if c.isalpha()]
    upper = [c for c in letters if c.isupper()]
    return {"length": len(text), "caps_ratio": len(upper) / len(letters) if len(letters) >= 10 else 0.0,
            "exclamations": text.count("!"), "has_url": bool(extract_urls(text))}


def clean_text(text: str) -> str:
    """Normalize while preserving Unicode letters for future multilingual retraining.

    The currently bundled classifier was trained without Devanagari examples; retaining
    Unicode here does not by itself make that model Devanagari-capable.
    """
    t = (text or "").lower()
    t = URL_RE.sub(" urltoken ", t)
    t = PHONE_RE.sub(" phonetoken ", t)
    t = DIGITS_RE.sub(" numtoken ", t)
    t = re.sub(r"[^\w\s']", " ", t, flags=re.UNICODE)
    t = t.replace("'", "")
    return re.sub(r"\s+", " ", t).strip()
