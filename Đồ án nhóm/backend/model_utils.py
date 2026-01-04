import os
from pathlib import Path
import json

BASE = Path(__file__).resolve().parent
# Allow outputs directory in several locations (backend/outputs or ../AI_models/outputs or top-level outputs)
CANDIDATES = [
    BASE / "outputs",
    BASE.parent / "AI_models" / "outputs",
    BASE.parent / "outputs",
]

OUTPUTS = next((p for p in CANDIDATES if p.exists()), CANDIDATES[0])

# PhoBERT checkpoint path (matching user's requirement)
PHOBERT_CKPT = str(OUTPUTS / "best_phobert.pt")
ACTIVE_MODEL = os.getenv("ACTIVE_MODEL", "phobert")

EXPECTED_FILES = {
    "tfidf": "tfidf_vectorizer.pkl",
    "sklearn_clf": "logreg_model.pkl",
    "bilstm": "best_bilstm.pt",
    "phobert": "best_phobert.pt",
}


def check_models_exist():
    missing = []
    found = {}
    for k, fname in EXPECTED_FILES.items():
        path = OUTPUTS / fname
        if path.exists():
            found[k] = str(path)
        else:
            missing.append(fname)
    return found, missing


def print_status():
    found, missing = check_models_exist()
    print("Model artifacts status:")
    for k, p in found.items():
        print(f"  - {k}: {p}")
    if missing:
        print("Missing files:")
        for m in missing:
            print(f"  - {m}")
    else:
        print("All expected artifacts are present in outputs/")


if __name__ == '__main__':
    print_status()
