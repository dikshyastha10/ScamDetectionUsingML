import pytest, os, tempfile
from src.predict import Predictor
from src.risk import assess
from app.app import create_app

@pytest.fixture(scope="module")
def P(): return Predictor()

CASES = [  # (text, type, sender, allowed labels)  -- the 8 cases from the plan, section 14
 ("Your OTP is 482913. Do not share it with anyone. - ABC Bank", "sms", "", {"Safe"}),
 ("Your account will be blocked today. Verify KYC now: http://bit.ly/x1y2", "sms", "", {"High-Risk"}),
 ("Reply with your OTP to confirm your refund", "sms", "", {"High-Risk"}),
 ("Your account is credited with Rs. 5,000 on 25-Nov.", "sms", "", {"Safe"}),
 ("Dear customer, we noticed unusual activity on your ABC Bank account. Please confirm your login.", "email", "support@abcbank-secure.xyz", {"High-Risk"}),
 ("http://203.0.113.5/abcbank/login", "url", "", {"High-Risk"}),
 ("Congratulations! You won a prize. Click to claim.", "sms", "", {"Suspicious", "High-Risk"}),
 ("Meeting at 5 pm, please bring the project files.", "sms", "", {"Safe"}),
 ("Your OTP is 482913. Do not share it with anyone. - ABC Bank", "sms", "9841234567", {"Suspicious", "High-Risk"}),
 ("https://www.abcbank.com.np/login", "url", "", {"Safe"}),
]

@pytest.mark.parametrize("text,it,sender,allowed", CASES)
def test_end_to_end(P, text, it, sender, allowed):
    r = assess(text, it, sender, P)
    assert r["label"] in allowed, (r["label"], r["risk_score"], r["reasons"])
    assert 0 <= r["risk_score"] <= 100 and r["reasons"]

def test_missing_components_rescale(P):
    r = assess("Meeting at 5 pm", "sms", "", P)
    assert set(r["components"]) == {"ml", "rules"}

@pytest.fixture()
def client():
    d = tempfile.mkdtemp(); app = create_app(os.path.join(d, "t.db")); app.testing = True
    return app.test_client()

def test_app_flow(client):
    assert client.get("/").status_code == 200
    r = client.post("/analyze", data={"input_type": "sms", "text": "Reply with your OTP to confirm your refund"}, follow_redirects=True)
    assert r.status_code == 200 and b"High-Risk" in r.data
    assert b"Reply with your OTP" in client.get("/history").data
    assert client.get("/history?label=Safe").status_code == 200
    assert b"1" in client.get("/dashboard").data
    assert client.get("/scan/999").status_code == 404

def test_app_validation_and_api(client):
    assert client.post("/analyze", data={"input_type": "sms", "text": "  "}).status_code == 302
    r = client.post("/api/analyze", json={"text": "Meeting at 5 pm", "input_type": "sms"})
    assert r.status_code == 200 and r.get_json()["label"] == "Safe"
    assert client.post("/api/analyze", json={"input_type": "sms"}).status_code == 400

def test_xss_escaped(client):
    r = client.post("/analyze", data={"input_type": "sms", "text": "<script>alert(1)</script>"}, follow_redirects=True)
    assert b"<script>alert(1)</script>" not in r.data

def test_document_request_scam_flagged(P):
    r = assess("Hello sir this is from ABC Bank KYC department. Please send photo of citizenship on WhatsApp to avoid blocking", "sms", "", P)
    assert r["label"] == "High-Risk"


def test_devanagari_message_requires_manual_review(P):
    result = assess("तपाईंको खाता आजै बन्द हुनेछ। केवाईसी अपडेट गर्नुहोस्।", "sms", "", P)
    assert result["language"] == "Nepali (Devanagari)"
    assert result["label"] == "Needs Review"
    assert result["coverage_note"]


def test_new_pages_and_history_export(client):
    assert client.get("/performance").status_code == 200
    assert client.get("/intelligence").status_code == 200
    client.post("/analyze", data={"input_type": "sms", "text": "Your account will be blocked today. Verify KYC now"})
    history = client.get("/history?q=blocked&label=High-Risk")
    assert history.status_code == 200
    exported = client.get("/history/export.csv?label=High-Risk")
    assert exported.status_code == 200
    assert b"message" in exported.data
