"""Banking-scam indicators for English, Romanized Nepali and selected Devanagari phrases."""
import re
from .preprocess import style_features

SECRET = r"(?:otp|pin|password|passcode|cvv|verification code|6 digit code|one time (?:password|code)|card number|card details|code sent)"
SOLICIT = re.compile(r"\b(?:share|send|give|provide|tell|read out|reply(?: with)?|enter|submit|confirm|pathau\w*|share garnu\w*)\b[^.!?]{0,60}" + SECRET + r"|" + SECRET + r"[^.!?]{0,30}\b(?:pathau\w*|share garnu\w*)", re.I)
NEGATION = re.compile(r"\b(?:do not|don't|dont|never|should not|nadinu\w*|nagarnu\w*|kasailai nadinu\w*)\b", re.I)
URGENCY = re.compile(r"\b(?:act now|immediately|urgent|within \d+ hours?|in \d+ hours?|today|tonight|turunt\w*|aajai|will be (?:blocked|suspended|frozen|locked|disabled|closed)|block hune\w*|band hune\w*|(?:account|khata) (?:block|suspend)\w*|final notice|expire\w*|avoid (?:the )?(?:blocking|block|suspension|closure|freezing|deactivation))\b", re.I)
KYC = re.compile(r"\b(?:verify (?:your )?(?:account|identity|kyc|details)|update your (?:kyc|details|information)|confirm your (?:details|identity|credentials)|kyc (?:has )?expired|kyc update|re-?register|reactivate|restore access|sign in at)\b|verify garn\w*|kyc update garn\w*", re.I)
PRIZE = re.compile(r"\b(?:congratulations|you (?:have )?won|lucky draw|lottery|prize|cashback|reward points|claim|inam|badhai)\b", re.I)
DOCS = re.compile(r"\b(?:send|share|upload|submit|pathau\w*)\b[^.!?]{0,40}\b(?:photo|picture|copy|scan|image)\b[^.!?]{0,30}\b(?:citizenship|passport|id card|national id|nid|licen[sc]e|card|nagarikta)\b", re.I)

# Selected patterns only: this is a conservative rule layer, not a Devanagari ML model.
DEV_SECRET = re.compile(r"(?:ओटिपी|ओटीपी|पासवर्ड|पिन|सुरक्षा कोड|गोप्य कोड)", re.I)
DEV_SOLICIT = re.compile(r"(?:पठाउनुहोस्|पठाउनुस्|दिनुहोस्|भन्नुहोस्|साझा गर्नुहोस्|टाइप गर्नुहोस्|उपलब्ध गराउनुहोस्)", re.I)
DEV_NEGATION = re.compile(r"(?:नदिनुहोस्|नदिनुस्|नबताउनुहोस्|नसाझा गर्नुहोस्|कसैलाई नदिनुहोस्|साझा नगर्नुहोस्)", re.I)
DEV_URGENCY = re.compile(r"(?:खाता.{0,12}(?:बन्द|ब्लक|रोक्का|निलम्बन)|तुरुन्त|आजै|तत्काल)", re.I)
DEV_KYC = re.compile(r"(?:केवाईसी|KYC).{0,25}(?:अपडेट|अद्यावधिक|पुष्टि|भर्नु)|(?:अपडेट|अद्यावधिक).{0,20}(?:खाता|केवाईसी|KYC)", re.I)
DEV_PRIZE = re.compile(r"(?:चिठ्ठा|लटरी|पुरस्कार|इनाम|उपहार)", re.I)
DEV_DOCS = re.compile(r"(?:नागरिकता|राहदानी|पासपोर्ट|परिचयपत्र).{0,25}(?:फोटो|प्रतिलिपि|कागजात)|(?:फोटो|कागजात).{0,25}(?:पठाउनुहोस्|अपलोड)", re.I)


def rule_check(text: str):
    """Return rule score, reasons and high-confidence override flags."""
    text = text or ""
    reasons, score, otp = [], 0.0, False
    doc = bool(DOCS.search(text))

    for sentence in re.split(r"(?<=[.!?।])\s+|\n", text):
        roman_request = bool(SOLICIT.search(sentence)) and not NEGATION.search(sentence)
        devanagari_request = bool(DEV_SECRET.search(sentence) and DEV_SOLICIT.search(sentence)) and not DEV_NEGATION.search(sentence)
        if roman_request or devanagari_request:
            otp = True
            break

    if otp:
        score += 0.6
        reasons.append("Asks you to share a secret code, PIN or password (banks should never ask for this)")
    if doc or DEV_DOCS.search(text):
        doc = True
        score += 0.40
        reasons.append("Asks you to send a photo/copy of an identity document by message")

    urgency = bool(URGENCY.search(text) or DEV_URGENCY.search(text))
    if urgency:
        score += 0.25
        reasons.append("Uses urgency or threat language")
    if KYC.search(text) or DEV_KYC.search(text):
        score += 0.30
        reasons.append("Asks you to verify or update account/KYC details")
    if PRIZE.search(text) or DEV_PRIZE.search(text):
        score += 0.30
        reasons.append("Uses prize, lottery or reward wording")

    st = style_features(text)
    if st["caps_ratio"] > 0.5:
        score += 0.15
        reasons.append("Excessive ALL CAPS")
    if st["exclamations"] >= 3:
        score += 0.10
        reasons.append("Repeated exclamation marks")

    return {"score": min(score, 1.0), "reasons": reasons, "otp_solicitation": otp,
            "doc_request": doc, "urgency": urgency}
