import csv
import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, render_template, request, redirect, url_for, jsonify, abort, Response
from src.common import ROOT
from src.predict import Predictor
from src.risk import assess
from app import db


def load_metrics():
    path = os.path.join(ROOT, "reports", "metrics.json")
    try:
        with open(path, encoding="utf-8") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError):
        return None


def create_app(db_path=None):
    app = Flask(__name__)
    app.config["DB_PATH"] = db_path
    db.init_db(db_path)
    predictor = Predictor()  # Load the model once at startup.
    app.extensions["scam_predictor"] = predictor

    def run_analysis(text, input_type, sender):
        result = assess(text, input_type, sender, predictor)
        scan_id = db.save_scan(result, input_type, text, sender, db_path)
        return result, scan_id

    @app.get("/")
    def index():
        return render_template("index.html", error=request.args.get("error"))

    @app.post("/analyze")
    def analyze():
        text = request.form.get("text", "").strip()
        input_type = request.form.get("input_type", "sms")
        sender = request.form.get("sender", "").strip()
        if not text or input_type not in ("sms", "email", "url") or len(text) > 10000 or len(sender) > 255:
            return redirect(url_for("index", error="Enter a message or URL (maximum 10,000 characters); sender must be under 256 characters."))
        _, scan_id = run_analysis(text, input_type, sender)
        return redirect(url_for("scan", scan_id=scan_id))

    @app.get("/scan/<int:scan_id>")
    def scan(scan_id):
        row = db.get_scan(scan_id, db_path) or abort(404)
        return render_template(
            "result.html", s=row,
            reasons=json.loads(row["reasons"] or "[]"),
            components=json.loads(row["components"] or "{}"),
            overrides=json.loads(row["overrides"] or "[]"),
        )

    @app.get("/history")
    def history():
        label = request.args.get("label", "")
        input_type = request.args.get("input_type", "")
        search = request.args.get("q", "").strip()
        scans = db.list_scans(label, input_type, search, path=db_path)
        return render_template("history.html", scans=scans, label=label,
                               input_type=input_type, search=search)

    @app.get("/history/export.csv")
    def export_history():
        scans = db.list_scans(
            request.args.get("label"), request.args.get("input_type"),
            request.args.get("q", "").strip(), limit=1000, path=db_path
        )
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["id", "created_at", "input_type", "language", "category",
                         "label", "risk_score", "sender", "message"])
        def safe_csv_cell(value):
            value = "" if value is None else str(value)
            # Prevent spreadsheet formula execution when exported text is opened in a sheet app.
            return "'" + value if value[:1] in ("=", "+", "-", "@", "\t", "\r") else value
        for scan in scans:
            writer.writerow([scan["id"], scan["created_at"], scan["input_type"],
                             scan["language"], scan["category"], scan["label"],
                             scan["risk_score"], safe_csv_cell(scan["sender"]),
                             safe_csv_cell(scan["input_text"])])
        return Response(
            "\ufeff" + output.getvalue(), mimetype="text/csv",
            headers={"Content-Disposition": "attachment; filename=scan-history.csv"}
        )

    @app.get("/dashboard")
    def dashboard():
        return render_template("dashboard.html", st=db.stats(db_path))

    @app.get("/performance")
    def performance():
        return render_template("performance.html", metrics=load_metrics())

    @app.get("/intelligence")
    def intelligence():
        return render_template("intelligence.html")

    @app.post("/api/analyze")
    def api_analyze():
        data = request.get_json(silent=True) or {}
        raw_text = data.get("text", "")
        raw_sender = data.get("sender", "")
        input_type = data.get("input_type", "sms")
        if not isinstance(raw_text, str) or not isinstance(raw_sender, str) or not isinstance(input_type, str):
            return jsonify(error="text, sender and input_type must be strings."), 400
        text, sender = raw_text.strip(), raw_sender.strip()
        if not text or len(text) > 10000 or len(sender) > 255 or input_type not in ("sms", "email", "url"):
            return jsonify(error="A message under 10,000 characters and a valid input_type are required."), 400
        result, scan_id = run_analysis(text, input_type, sender)
        result["id"] = scan_id
        return jsonify(result)

    return app


if __name__ == "__main__":
    create_app().run(debug=False, port=5000)
