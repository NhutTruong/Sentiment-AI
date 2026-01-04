#!/usr/bin/env python3
"""Lightweight CPU profiling harness for the project.

This script profiles the sklearn-based sentiment path, topic modeling, keyword extraction,
and urgency scoring. It tries to import `ai_utils`; if that fails it performs
equivalent operations locally to still measure representative costs.

Outputs:
 - prints top functions by cumulative time
 - writes a pstats file to '?? án nhóm/profile_lightweight.prof'
"""
import cProfile
import pstats
import io
import time
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROF_OUT = ROOT / "profile_lightweight.prof"

# Sample (ASCII-only) texts used for profiling
SAMPLES = [
    "Product is defective, need urgent support",
    "Delivery delayed, request refund",
    "Very dissatisfied with the service",
    "Product does not match description",
    "Device broke after two days of use",
    "Staff attitude was poor, needs resolution",
    "Cannot activate account",
    "Request refund immediately",
    "Items lost during shipment",
    "Product works intermittently"
]

N = 500

print("Profile harness starting — lightweight scope (sklearn paths)")
use_target = False

try:
    import ai_utils as target
    print("Imported ai_utils module — profiling its functions where possible.")
    use_target = True
except Exception:
    print("Failed to import ai_utils (will fallback to local profiling).\nDetails:")
    traceback.print_exc()

pr = cProfile.Profile()
pr.enable()
start = time.time()

# 1) Profile sklearn sentiment loop
try:
    if use_target:
        # ensure sklearn models are loaded into module cache
        tfidf, clf = target.load_sklearn_sentiment()
        print(f"Loaded sklearn models via ai_utils: tfidf={tfidf is not None}, clf={clf is not None}")
        for i in range(N):
            txt = SAMPLES[i % len(SAMPLES)]
            _ = target.analyze_sentiment(txt, use_lightweight=True)
    else:
        # Fallback: load joblib models directly if available
        import joblib
        tfidf_path = ROOT / "outputs" / "tfidf_vectorizer.pkl"
        clf_path = ROOT / "outputs" / "logreg_model.pkl"
        if tfidf_path.exists() and clf_path.exists():
            tfidf = joblib.load(str(tfidf_path))
            clf = joblib.load(str(clf_path))
            for i in range(N):
                txt = SAMPLES[i % len(SAMPLES)]
                X = tfidf.transform([txt])
                _ = clf.predict_proba(X)
        else:
            print("Sklearn model files not found — skipping sklearn sentiment profiling.")
except Exception:
    print("Error during sklearn sentiment profiling:")
    traceback.print_exc()

# 2) Profile topic modeling on a moderate batch
try:
    texts_topic = [SAMPLES[i % len(SAMPLES)] for i in range(200)]
    if use_target:
        _ = target.topic_modeling(texts_topic, n_topics=5, top_n_terms=6)
    else:
        # replicate the same steps (TfidfVectorizer + TruncatedSVD + KMeans)
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.decomposition import TruncatedSVD
        from sklearn.cluster import KMeans
        import numpy as np

        vectorizer = TfidfVectorizer(max_features=2000, ngram_range=(1, 2))
        X = vectorizer.fit_transform(texts_topic)
        n_components = min(50, X.shape[1] - 1) if X.shape[1] > 1 else 1
        svd = TruncatedSVD(n_components=n_components, random_state=0)
        X_reduced = svd.fit_transform(X)
        n_clusters = min(5, max(1, X_reduced.shape[0]))
        kmeans = KMeans(n_clusters=n_clusters, random_state=0)
        labels = kmeans.fit_predict(X_reduced)

except Exception:
    print("Error during topic modeling profiling:")
    traceback.print_exc()

# 3) Profile extract_keywords and urgency scoring over sample set
try:
    if use_target:
        for t in texts_topic[:100]:
            _ = target.extract_keywords([t], top_n=6)
            _ = target.score_urgency(t)
    else:
        # local implementations: simple TF-IDF keywords and urgency heuristics
        from sklearn.feature_extraction.text import TfidfVectorizer
        vectorizer = TfidfVectorizer(max_features=1000)
        vectorizer.fit(texts_topic)
        for t in texts_topic[:100]:
            _ = vectorizer.transform([t])
            # urgency heuristic
            txt = t.lower()
            kw_list = ["urgent", "immediately", "refund", "broken", "delay"]
            _ = sum(1 for kw in kw_list if kw in txt)
except Exception:
    print("Error during keywords/urgency profiling:")
    traceback.print_exc()

pr.disable()

duration = time.time() - start
print(f"Profiling completed in {duration:.2f}s — writing stats to {PROF_OUT}")

# Print top stats
s = io.StringIO()
ps = pstats.Stats(pr, stream=s).sort_stats("cumulative")
ps.print_stats(30)
print(s.getvalue())

try:
    pr.dump_stats(str(PROF_OUT))
    print(f"Saved profiler data to {PROF_OUT}")
except Exception:
    print("Failed to save profiler output:")
    traceback.print_exc()

print("Done.")
