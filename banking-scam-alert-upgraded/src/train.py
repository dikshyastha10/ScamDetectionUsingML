"""Train + compare Naive Bayes, Logistic Regression, Linear SVM (TF-IDF). Pick by validation F1,
test ONCE, evaluate on held-out Nepal-style set, save model + metrics + confusion matrices."""
import json, joblib, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.model_selection import cross_val_score, StratifiedKFold
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix
from .preprocess import clean_text

def pipe(clf):
    return Pipeline([("tfidf", TfidfVectorizer(preprocessor=clean_text, ngram_range=(1, 2), min_df=2, sublinear_tf=True)), ("clf", clf)])

CANDIDATES = {
    "Naive Bayes": lambda: pipe(MultinomialNB(alpha=0.1)),
    "Logistic Regression": lambda: pipe(LogisticRegression(max_iter=2000, C=10, class_weight="balanced")),
    "Linear SVM (calibrated)": lambda: pipe(CalibratedClassifierCV(LinearSVC(C=1, class_weight="balanced"), cv=3)),
}

def metrics(model, df):
    y, p = df["label"].values, model.predict_proba(df["text"])[:, 1]
    yh = (p >= 0.5).astype(int)
    return {"accuracy": accuracy_score(y, yh), "precision": precision_score(y, yh), "recall": recall_score(y, yh),
            "f1": f1_score(y, yh), "roc_auc": roc_auc_score(y, p), "confusion": confusion_matrix(y, yh).tolist()}

def main():
    tr, va, te = (pd.read_csv(f"data/processed/{n}.csv") for n in ("train", "val", "test"))
    nep = pd.read_csv("data/nepal_test.csv")
    cv = StratifiedKFold(5, shuffle=True, random_state=42)
    results, fitted = {}, {}
    for name, make in CANDIDATES.items():
        cvf1 = cross_val_score(make(), tr["text"], tr["label"], cv=cv, scoring="f1").mean()
        m = make().fit(tr["text"], tr["label"]); fitted[name] = m
        results[name] = {"cv_f1": cvf1, "val": metrics(m, va)}
        print(f"{name:26s} cvF1={cvf1:.3f}  valF1={results[name]['val']['f1']:.3f}  valP={results[name]['val']['precision']:.3f} valR={results[name]['val']['recall']:.3f}")
    best = max(results, key=lambda k: results[k]["val"]["f1"])
    model = fitted[best]
    final = {"best_model": best, "comparison": results, "test": metrics(model, te), "nepal_test": metrics(model, nep),
             "sizes": {"train": len(tr), "val": len(va), "test": len(te), "nepal_test": len(nep)}}
    print("\nBEST:", best); print("TEST      ", {k: round(v, 3) for k, v in final["test"].items() if k != "confusion"})
    print("NEPAL TEST", {k: round(v, 3) for k, v in final["nepal_test"].items() if k != "confusion"})
    joblib.dump(model, "models/scam_model.joblib")
    json.dump(final, open("reports/metrics.json", "w"), indent=2)
    fig, ax = plt.subplots(1, 2, figsize=(8, 3.4))
    for a, key, title in zip(ax, ("test", "nepal_test"), ("Public test set", "Nepal-style held-out set")):
        cm = np.array(final[key]["confusion"]); a.imshow(cm, cmap="Blues"); a.set_title(title, fontsize=10)
        a.set_xticks([0, 1], ["Legit", "Scam"]); a.set_yticks([0, 1], ["Legit", "Scam"]); a.set_xlabel("Predicted"); a.set_ylabel("Actual")
        for i in range(2):
            for j in range(2): a.text(j, i, cm[i, j], ha="center", va="center", color="white" if cm[i, j] > cm.max() / 2 else "black")
    plt.tight_layout(); plt.savefig("reports/confusion_matrices.png", dpi=150)

if __name__ == "__main__":
    main()
