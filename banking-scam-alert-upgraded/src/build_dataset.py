"""Merge SMS Spam Collection + Nepal-style TRAIN set -> dedupe -> stratified 70/15/15 split."""
import pandas as pd
from sklearn.model_selection import train_test_split
from .preprocess import clean_text

def main():
    sms = pd.read_csv("data/raw/sms_spam.tsv", sep="\t", header=None, names=["tag", "text"])
    sms["label"] = (sms["tag"] == "spam").astype(int); sms["source"] = "sms_spam_collection"
    nep = pd.read_csv("data/nepal_train.csv")
    df = pd.concat([sms[["text", "label", "source"]], nep], ignore_index=True)
    df = df.dropna(subset=["text"]); df["text"] = df["text"].astype(str).str.strip()
    df = df[df["text"] != ""]
    n0 = len(df)
    df["key"] = df["text"].map(clean_text)
    df = df.drop_duplicates(subset="key").drop(columns="key")     # dedupe BEFORE splitting
    # remove anything that also appears in the held-out Nepal test set
    test = pd.read_csv("data/nepal_test.csv"); tk = set(test["text"].map(clean_text))
    df = df[~df["text"].map(clean_text).isin(tk)]
    print(f"rows {n0} -> {len(df)} after dedupe; scam share {df.label.mean():.1%}")
    strat = df["label"].astype(str) + df["source"]
    tr, tmp = train_test_split(df, test_size=0.30, stratify=strat, random_state=42)
    va, te = train_test_split(tmp, test_size=0.50, stratify=(tmp["label"].astype(str) + tmp["source"]), random_state=42)
    for n, d in (("train", tr), ("val", va), ("test", te)):
        d.to_csv(f"data/processed/{n}.csv", index=False); print(n, len(d), "scam", int(d.label.sum()))

if __name__ == "__main__":
    main()
