# Final presentation guide — Banking Scam Alert

## Suggested 5–7 minute demonstration

1. **Introduce the problem (30–45 sec).** Explain that phishing messages can imitate banks and wallets, use urgency, request OTPs, or direct users to look-alike URLs.
2. **Show the scanner (1–2 min).** Try the built-in examples:
   - `Genuine OTP` — demonstrate that a normal security message saying not to share the OTP should not automatically be labelled as a scam.
   - `KYC link scam` — demonstrate the combination of message wording and URL analysis.
   - `Romanized Nepali` — demonstrate Romanized Nepali-style input.
   - `Devanagari review` — explain honestly that the current text model does not yet have Devanagari training data, so it requests manual review unless a strong risk rule fires.
3. **Explain a result (45 sec).** Point out the verdict, risk score, language heuristic, category, reasons and individual signal scores. Explain that the score is a heuristic, not a calibrated fraud probability.
4. **Show the dashboard and history (45 sec).** Run two or three sample scans first, then show local counts, recent activity, filters and CSV export.
5. **Show model evaluation (1 min).** Compare Naive Bayes, Logistic Regression and calibrated Linear SVM. Explain precision, recall, F1 and the confusion matrix. Explicitly state that the Nepal-style test set is synthetic and is not proof of real-world Nepal performance.
6. **Show the scam guide (30 sec).** Highlight OTP safety, KYC impersonation, prize scams, identity-document requests and official reporting resources.

## Questions your teacher may ask

**Why did you combine ML and rules?**

The text model learns wording patterns from labelled examples. Rules add transparent checks for high-risk requests such as sharing an OTP, urgent KYC threats, identity-document requests and suspicious links. Combining them gives the user reasons rather than only a class label.

**How do you handle false positives?**

The dashboard reports precision, recall, F1 and confusion matrices. The team should review false positives and add diverse legitimate message examples before deployment. A low score is not a guarantee that a message is genuine.

**Does it support Nepali?**

Romanized Nepali-style samples are included in the synthetic training examples. The bundled ML text model is not trained on Devanagari messages. Devanagari currently receives selected rule/URL checks and a `Needs Review` label to avoid overclaiming language coverage. More consented, labelled Devanagari SMS examples and model retraining are required.

**Are the Nepal accuracy values real-world results?**

No. The Nepal-style held-out set is synthetic, generated from separate templates. It is useful for a controlled prototype check but can be optimistic. Real-world claims require independently collected, consented and anonymized Nepalese SMS samples.

**Does the app connect to a bank or open suspicious links?**

No. The prototype operates locally, checks URLs heuristically and does not visit suspicious links or connect to a bank's private systems.

## Before presenting

- Install packages with `pip install -r requirements.txt`.
- Run `python app/app.py` from the project root.
- Open `http://127.0.0.1:5000`.
- Run `python -m pytest -q` after dependencies are installed.
- Use only fictional/demo messages in the presentation. Never display real OTPs, passwords, account numbers or private SMS records.
- Run a few scans before showing the dashboard so the charts and history are populated.
