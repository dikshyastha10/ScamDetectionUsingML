"""Combine ML probability, URL, sender and rule signals into a transparent verdict."""
from .preprocess import extract_urls
from .url_analyzer import analyze_url
from .rules import rule_check
from .sender_check import sender_check
from .language import detect_language, needs_manual_review

W = {"ml": 0.55, "url": 0.25, "sender": 0.10, "rules": 0.10}
SAFE_MAX, SUSP_MAX = 40, 70


def label_for(score: int) -> str:
    return "Safe" if score < SAFE_MAX else ("Suspicious" if score < SUSP_MAX else "High-Risk")


def category_for(input_type, rules, url_reasons, sender_reasons, reasons):
    if input_type == "url":
        return "URL / phishing check"
    if rules.get("otp_solicitation"):
        return "OTP / PIN solicitation"
    if rules.get("doc_request"):
        return "Identity-document request"
    if any("KYC" in r or "verify/update" in r for r in reasons):
        return "KYC / account verification"
    if any("prize" in r.lower() or "lottery" in r.lower() for r in reasons):
        return "Prize / lottery"
    if sender_reasons:
        return "Possible sender impersonation"
    if url_reasons:
        return "Suspicious link"
    if input_type == "email":
        return "Email security check"
    return "General message check"


def assess(text: str, input_type: str = "sms", sender: str = "", predictor=None):
    """input_type: sms | email | url. predictor.predict returns prob and top_words."""
    text = (text or "").strip()
    language = detect_language(text)
    limited_coverage = needs_manual_review(language)
    comps, reasons = {}, []
    ml_info = None

    if input_type == "url":
        urls = [text]
        rules = {"score": 0.0, "reasons": [], "otp_solicitation": False,
                 "doc_request": False, "urgency": False}
    else:
        urls = extract_urls(text)
        rules = rule_check(text)
        if predictor is not None:
            ml_info = predictor.predict(text)
            comps["ml"] = ml_info["prob"]
        comps["rules"] = rules["score"]

    url_best, url_reasons = 0.0, []
    for url in urls:
        signal, signal_reasons = analyze_url(url)
        if signal >= url_best:
            url_best = signal
        url_reasons.extend([f"{reason} [{url[:40]}]" if len(urls) > 1 else reason
                            for reason in signal_reasons])
    if urls:
        comps["url"] = url_best
    reasons.extend(url_reasons)

    sender_result = sender_check(text, sender, input_type) if input_type != "url" else None
    sender_reasons = []
    if sender_result is not None:
        comps["sender"] = sender_result["score"]
        sender_reasons = sender_result["reasons"]
        reasons.extend(sender_reasons)

    if input_type == "url":
        comps.pop("rules", None)

    total_weight = sum(W[key] for key in comps) or 1.0
    score = 100 * sum(W[key] * value for key, value in comps.items()) / total_weight
    overrides = []
    if rules["otp_solicitation"]:
        score = max(score, 70); overrides.append("otp")
    if rules.get("doc_request"):
        score = max(score, 70 if rules["urgency"] else SAFE_MAX); overrides.append("doc")
    if comps.get("url", 0) >= 0.5:
        score = max(score, 70); overrides.append("url")
    if sender_result and sender_result.get("spoofed"):
        score = max(score, 70); overrides.append("spoof")
    elif sender_result and sender_result["score"] >= 0.6:
        score = max(score, SAFE_MAX); overrides.append("sender")

    score = int(round(min(score, 100)))
    reasons = rules["reasons"] + reasons
    if ml_info:
        words = ml_info.get("top_words", [])
        if words and ml_info["prob"] >= 0.5:
            reasons.append("Text model found scam-like wording (" + ", ".join(words[:5]) +
                           f"); estimated scam probability {ml_info['prob'] * 100:.0f}%")
        elif ml_info["prob"] >= 0.5:
            reasons.append(f"Text model estimated scam probability: {ml_info['prob'] * 100:.0f}%")

    label = label_for(score)
    coverage_note = None
    if limited_coverage:
        coverage_note = (
            "The message contains Devanagari text, but the current text classifier was not trained "
            "on Devanagari SMS. URL and selected rule checks still run; this result is not a reliable "
            "safe/scam determination. Verify through the official organization."
        )
        reasons.append("Limited model coverage for Devanagari script; manual verification is required")
        if score < 70:
            label = "Needs Review"
    if not reasons and label == "Safe":
        reasons = ["No major warning signs found by the available checks"]

    category = category_for(input_type, rules, url_reasons, sender_reasons, reasons)
    return {
        "label": label,
        "risk_score": score,
        "reasons": reasons[:8],
        "ml_prob": (ml_info or {}).get("prob"),
        "components": {key: round(value, 3) for key, value in comps.items()},
        "overrides": overrides,
        "language": language,
        "category": category,
        "coverage_note": coverage_note,
    }
