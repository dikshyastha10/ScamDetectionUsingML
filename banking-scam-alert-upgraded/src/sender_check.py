"""Sender verification against data/known_senders.json. Returns None if no sender given."""
import re
from .common import load_banks, edit_distance, host_matches_domain

FREE_MAIL = ("gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "mail.com")

def mentioned_banks(text):
    t = (text or "").lower()
    return [b for b in load_banks() if any(a in t for a in b["aliases"])]

def sender_check(text: str, sender: str, input_type: str = "sms"):
    sender = (sender or "").strip()
    if not sender: return None
    banks, claimed = load_banks(), mentioned_banks(text)
    reasons, score = [], 0.0
    if "@" in sender:
        dom = sender.split("@")[-1].lower()
        official = any(host_matches_domain(dom, d) for b in banks for d in b["domains"])
        if official: return {"score": 0.0, "reasons": [], "spoofed": False}
        flat = dom.replace("-", "").replace(".", "")
        spoof = [b for b in banks if b["brand"] in flat or edit_distance(dom.split(".")[0].replace("-", ""), b["brand"]) in (1, 2)]
        if spoof:
            score = 0.9; reasons.append(f"Sender domain '{dom}' imitates {spoof[0]['name']} but is not an official domain")
            return {"score": score, "reasons": reasons, "spoofed": True}
        if claimed and dom in FREE_MAIL:
            score = 0.6; reasons.append(f"Message claims to be {claimed[0]['name']} but was sent from a free-mail address ({dom})")
        elif claimed:
            score = 0.8; reasons.append(f"Message names {claimed[0]['name']} but sender domain '{dom}' is not on its official list")
        return {"score": score, "reasons": reasons, "spoofed": False}
    ids = {s.upper() for b in banks for s in b["sender_ids"]}
    if sender.upper() in ids: return {"score": 0.0, "reasons": [], "spoofed": False}
    if claimed:
        if re.fullmatch(r"\+?\d[\d\s-]{6,}", sender):
            score = 0.6; reasons.append(f"Message claims to be {claimed[0]['name']} but comes from an ordinary phone number")
        else:
            score = 0.8; reasons.append(f"Sender ID '{sender}' does not match any known sender for {claimed[0]['name']}")
    return {"score": score, "reasons": reasons, "spoofed": False}
