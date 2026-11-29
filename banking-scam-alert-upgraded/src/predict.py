"""Load the trained model once; predict scam probability and explain top contributing words."""
import os, joblib, numpy as np
from .common import ROOT

class Predictor:
    def __init__(self, path=None):
        self.model = joblib.load(path or os.path.join(ROOT, "models", "scam_model.joblib"))
        self.vec, self.clf = self.model.named_steps["tfidf"], self.model.named_steps["clf"]
        self.names = np.array(self.vec.get_feature_names_out()); self.w = self._weights()

    def _weights(self):
        c = self.clf
        if hasattr(c, "coef_"): return c.coef_.ravel()
        if hasattr(c, "feature_log_prob_"): return c.feature_log_prob_[1] - c.feature_log_prob_[0]
        if hasattr(c, "calibrated_classifiers_"):
            return np.mean([cc.estimator.coef_.ravel() for cc in c.calibrated_classifiers_], axis=0)
        return None

    def predict(self, text: str) -> dict:
        X = self.vec.transform([text]); prob = float(self.model.predict_proba([text])[0, 1])
        words = []
        if self.w is not None:
            contrib = X.toarray().ravel() * self.w
            idx = np.argsort(contrib)[::-1][:5]
            words = [str(self.names[i]) for i in idx if contrib[i] > 0 and "token" not in self.names[i]]
        return {"prob": prob, "top_words": words}
