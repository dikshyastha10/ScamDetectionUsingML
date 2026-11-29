"""Rule-based URL analyzer (standard library only). Returns (score 0-1, reasons)."""
import re
from urllib.parse import urlparse
from .common import load_banks, edit_distance, host_matches_domain

SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "is.gd", "cutt.ly", "rb.gy"}
KEYWORDS = ["login", "verify", "update", "secure", "account", "kyc", "otp", "confirm"]
BAD_TLDS = (".xyz", ".top", ".icu", ".tk", ".online", ".site")
IP_RE = re.compile(r"^\d{1,3}(\.\d{1,3}){3}$")

def analyze_url(url: str):
    raw = url.strip()
    parsed = urlparse(raw if "://" in raw else "http://" + raw)
    host = (parsed.hostname or "").lower()
    reasons, score = [], 0.0
    def hit(w, why):
        nonlocal score; score += w; reasons.append(why)

    banks = load_banks()
    legit = any(host_matches_domain(host, d) for b in banks for d in b["domains"])
    if IP_RE.match(host): hit(0.30, "Link uses a raw IP address instead of a domain name")
    if "@" in raw: hit(0.25, "Link contains '@', which can hide the real destination")
    if host in SHORTENERS: hit(0.25, f"Link uses a URL shortener ({host}) that hides the real destination")
    if "xn--" in host: hit(0.25, "Domain uses punycode (look-alike characters)")
    if not legit:
        flat = host.replace("-", "").replace(".", "")
        label = host.split(".")[-3] if host.count(".") >= 2 and host.split(".")[-2] in ("com", "co", "org") else (host.split(".")[-2] if "." in host else host)
        for b in banks:
            if b["brand"] in flat or edit_distance(label.replace("-", ""), b["brand"]) in (1, 2):
                hit(0.35, f"Domain imitates {b['name']} but is not its official domain ({b['domains'][0]})"); break
    if host.count(".") > 3: hit(0.15, "Unusually many subdomains")
    found = [k for k in KEYWORDS if k in (parsed.path + "." + host).lower()]
    if found and not legit: hit(0.15, "Contains sensitive keywords: " + ", ".join(found[:3]))
    if parsed.scheme != "https": hit(0.10, "Link is not HTTPS")
    if len(raw) > 75: hit(0.10, "Very long URL")
    dom = host.rsplit(".", 1)[0]
    if dom.count("-") >= 2 or sum(c.isdigit() for c in dom) >= 4 and not IP_RE.match(host): hit(0.10, "Many hyphens or digits in the domain")
    if host.endswith(BAD_TLDS): hit(0.10, f"Domain ends in a frequently abused TLD (.{host.rsplit('.',1)[-1]})")
    return min(score, 1.0), reasons
