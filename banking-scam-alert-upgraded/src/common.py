import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load_banks():
    with open(os.path.join(ROOT, "data", "known_senders.json"), encoding="utf-8") as f:
        return json.load(f)["banks"]

def edit_distance(a: str, b: str) -> int:
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]

def host_matches_domain(host: str, domain: str) -> bool:
    return host == domain or host.endswith("." + domain)
