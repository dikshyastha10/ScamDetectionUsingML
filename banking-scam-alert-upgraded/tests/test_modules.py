import pytest
from src.preprocess import clean_text, extract_urls, style_features
from src.rules import rule_check
from src.url_analyzer import analyze_url
from src.sender_check import sender_check

def test_clean_text_tokens():
    out = clean_text("Verify NOW at http://bit.ly/x1 or call 9841234567, OTP 482913!")
    assert "urltoken" in out and "phonetoken" in out and "numtoken" in out and "http" not in out

def test_extract_urls():
    assert extract_urls("see http://a.com/x. and bit.ly/abc") == ["http://a.com/x", "bit.ly/abc"]

def test_style_features_before_cleaning():
    f = style_features("URGENT!!! CLICK HERE NOW!!!")
    assert f["caps_ratio"] > 0.9 and f["exclamations"] == 6

def test_otp_negation_not_flagged():
    assert not rule_check("Your OTP is 482913. Do not share it with anyone.")["otp_solicitation"]
    assert not rule_check("Never share your PIN with anyone, including bank staff.")["otp_solicitation"]

def test_otp_solicitation_flagged():
    for t in ["Reply with your OTP to confirm your refund", "Please share your PIN and OTP now", "Tapaiko OTP pathaunuhos"]:
        assert rule_check(t)["otp_solicitation"], t

def test_urgency_and_kyc():
    r = rule_check("Your account will be blocked today. Verify KYC now")
    assert r["score"] >= 0.5

def test_url_checks():
    assert analyze_url("http://203.0.113.5/abcbank/login")[0] >= 0.5
    assert analyze_url("http://bit.ly/x")[0] >= 0.25
    assert analyze_url("https://www.abcbank.com.np/login")[0] == 0.0
    assert analyze_url("http://abcbank-secure.xyz/verify")[0] >= 0.5
    assert analyze_url("http://abcbanl.com/login")[0] >= 0.35   # typosquat (edit distance 1)

def test_sender_checks():
    assert sender_check("Your ABC Bank OTP", "") is None
    assert sender_check("Your ABC Bank OTP", "ABCBANK")["score"] == 0
    assert sender_check("ABC Bank notice", "support@abcbank-secure.xyz", "email")["spoofed"]
    assert sender_check("ABC Bank notice", "abcbank.help@gmail.com", "email")["score"] >= 0.6
    assert sender_check("ABC Bank notice", "9841234567")["score"] >= 0.6
    assert sender_check("ABC Bank notice", "noreply@abcbank.com.np", "email")["score"] == 0

def test_document_request_rule():
    r = rule_check("Please send photo of citizenship on WhatsApp to avoid blocking")
    assert r["doc_request"] and r["urgency"]
    assert not rule_check("Your KYC update request has been received at the branch.")["doc_request"]

def test_language_heuristics_and_devanagari_review():
    from src.language import detect_language, needs_manual_review
    assert detect_language("Tapai ko khata block hunecha") == "Nepali (Romanized)"
    assert detect_language("तपाईंको खाता बन्द हुनेछ।") == "Nepali (Devanagari)"
    assert needs_manual_review("Nepali (Devanagari)")


def test_devanagari_otp_request_rule():
    assert rule_check("कृपया आफ्नो ओटीपी पठाउनुहोस्।")["otp_solicitation"]
    assert not rule_check("आफ्नो ओटीपी कसैलाई नदिनुहोस्।")["otp_solicitation"]


def test_devanagari_kyc_rule():
    result = rule_check("तपाईंको खाता आजै बन्द हुनेछ। केवाईसी अपडेट गर्नुहोस्।")
    assert result["urgency"]
    assert any("KYC" in reason for reason in result["reasons"])
