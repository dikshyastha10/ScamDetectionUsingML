# Banking Scam Alert — Nepal SMS Shield

A local-first academic prototype for checking SMS, email text and URLs. The serialized classifier expects scikit-learn 1.9.1, so that version is pinned in `requirements.txt`. It combines a scikit-learn text classifier with URL checks, sender checks and transparent rule-based warning indicators. The web interface in this ZIP is **Flask + Jinja templates**, not Streamlit.

## Quick start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app/app.py
```

Open `http://127.0.0.1:5000` in a browser. The model is loaded once when the app starts. Run tests from the project root:

```bash
python -m pytest -q
```

To retrain using the included data:

```bash
python data/gen_nepal.py
python -m src.build_dataset
python -m src.train
```

## Main screens

- **Scanner:** analyze an SMS, email body or URL; optionally provide the sender.
- **Dashboard:** local scan counts, recent activity and charts.
- **History:** search and filter past analyses; export the filtered records to CSV.
- **Model performance:** compare the stored validation results and inspect public/synthetic test metrics.
- **Scam guide:** Nepal-relevant awareness categories and official information links.

## Analysis pipeline

1. **Text model:** TF-IDF with a Naive Bayes / Logistic Regression / calibrated Linear SVM comparison; the best validation-F1 model is saved as `models/scam_model.joblib`.
2. **URL analyzer:** checks IP hosts, shorteners, lookalike domains, punycode, keywords, subdomains and other heuristic signals.
3. **Rules:** looks for requests for OTP/PIN/password, urgency, KYC, prizes and identity documents; selected English, Romanized Nepali and Devanagari patterns are included.
4. **Sender check:** compares senders with `data/known_senders.json`.
5. **Risk engine:** combines available signals into a 0–100 risk score and a verdict.
6. **Explainability:** displays reasons and component signal scores. The risk score is a heuristic, not a calibrated probability of fraud.

## Language coverage — read before presenting

- The bundled text model was trained on the English SMS Spam Collection plus **synthetic English and Romanized-Nepali-style examples**.
- The current text model has **not** been trained on a genuine Devanagari SMS corpus. Devanagari input receives selected rule and URL checks and is labelled **Needs Review** unless a high-risk override fires. It must not be described as full Devanagari ML support.
- Language identification is a lightweight heuristic, not a validated language-identification model.
- Bank names and sender IDs in `data/known_senders.json` are fictional demonstration entries. Replace them only with verified, authorized data.

## How to interpret the metrics

The included `reports/metrics.json` records the model evaluation performed when this artifact was prepared:

- The public test set comes from the English SMS Spam Collection.
- The Nepal-style held-out test set is synthetic and uses a separate family of templates from the synthetic training set.
- The Nepal-style set is not a collection of real Nepalese user messages and is likely optimistic because it is synthetic and authored with the same generator.
- High scores on these datasets do not establish real-world Nepal performance. Collect consented, anonymized and independently labelled messages before making local-performance claims.

## Privacy and safety notes

- Scans are stored locally in SQLite (`app/scans.db`). The history CSV export includes message text and sender fields; protect the export and redact personal information before sharing.
- Do not paste real OTPs, passwords, PINs, full account numbers or other sensitive details into a class demonstration.
- The scanner is a decision-support prototype, not proof that a message is genuine or fraudulent. Always verify financial requests with the organization through a known official channel.
- URL checks are heuristic; the app does not visit or resolve suspicious URLs.

## Project layout

```text
app/        Flask routes, SQLite database, Jinja templates, local CSS/JS
src/        preprocessing, language heuristics, ML prediction, rules, URL/sender checks
models/     trained scikit-learn pipeline
reports/    stored model metrics and confusion-matrix image
data/       source data, synthetic generator and demo sender list
tests/      unit and application tests
```
