"""
Script to check model loading and verify checkpoint paths
Run: python backend/check_model_loading.py
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from backend import model_utils
import torch
import joblib

print("=" * 60)
print("MODEL CHECKPOINT VERIFICATION")
print("=" * 60)

# Check outputs directory
print(f"\n📁 Outputs directory: {model_utils.OUTPUTS}")
print(f"   Exists: {model_utils.OUTPUTS.exists()}")

# Check all expected files
print("\n📋 Checking model files:")
found, missing = model_utils.check_models_exist()

for model_name, path in found.items():
    file_path = Path(path)
    size_mb = file_path.stat().st_size / (1024 * 1024) if file_path.exists() else 0
    print(f"  ✅ {model_name:15} - {path}")
    print(f"     Size: {size_mb:.2f} MB")

if missing:
    print("\n❌ Missing files:")
    for fname in missing:
        print(f"  - {fname}")

# Check checkpoint contents
print("\n🔍 Inspecting checkpoints:")

# PhoBERT checkpoint
if "phobert" in found:
    try:
        ckpt_path = Path(found["phobert"])
        state = torch.load(str(ckpt_path), map_location="cpu")
        state_dict = state.get("state_dict", state)
        
        print(f"\n📦 PhoBERT checkpoint: {ckpt_path.name}")
        print(f"   Type: {type(state)}")
        
        if isinstance(state, dict):
            print(f"   Keys: {list(state.keys())[:10]}...")
            if "num_labels" in state:
                print(f"   ✅ num_labels: {state['num_labels']}")
        
        if isinstance(state_dict, dict):
            # Check fc layer
            for key in state_dict.keys():
                if 'fc.weight' in key:
                    shape = state_dict[key].shape
                    num_labels = shape[0]
                    print(f"   ✅ Detected num_labels: {num_labels} (from fc.weight shape: {shape})")
                    break
                elif 'fc.bias' in key:
                    num_labels = state_dict[key].shape[0]
                    print(f"   ✅ Detected num_labels: {num_labels} (from fc.bias shape)")
                    break
    except Exception as e:
        print(f"   ❌ Error inspecting PhoBERT: {e}")

# BiLSTM checkpoint
if "bilstm" in found:
    try:
        ckpt_path = Path(found["bilstm"])
        state = torch.load(str(ckpt_path), map_location="cpu")
        state_dict = state.get("state_dict", state)
        
        print(f"\n📦 BiLSTM checkpoint: {ckpt_path.name}")
        print(f"   Type: {type(state)}")
        
        if isinstance(state, dict):
            print(f"   Keys: {list(state.keys())[:10]}...")
            if "num_labels" in state:
                print(f"   ✅ num_labels: {state['num_labels']}")
        
        if isinstance(state_dict, dict):
            # Check classifier layer
            for key in state_dict.keys():
                if 'classifier.weight' in key or 'fc.weight' in key:
                    shape = state_dict[key].shape
                    num_labels = shape[0]
                    print(f"   ✅ Detected num_labels: {num_labels} (from classifier/fc.weight shape: {shape})")
                    break
                elif 'classifier.bias' in key or 'fc.bias' in key:
                    num_labels = state_dict[key].shape[0]
                    print(f"   ✅ Detected num_labels: {num_labels} (from classifier/fc.bias)")
                    break
    except Exception as e:
        print(f"   ❌ Error inspecting BiLSTM: {e}")

# Sklearn models
if "sklearn_clf" in found or "tfidf" in found:
    print(f"\n📦 Sklearn models:")
    if "tfidf" in found:
        try:
            tfidf = joblib.load(found["tfidf"])
            print(f"   ✅ TF-IDF loaded: {type(tfidf).__name__}")
            print(f"      Vocabulary size: {len(tfidf.vocabulary_) if hasattr(tfidf, 'vocabulary_') else 'N/A'}")
        except Exception as e:
            print(f"   ❌ Error loading TF-IDF: {e}")
    
    if "sklearn_clf" in found:
        try:
            clf = joblib.load(found["sklearn_clf"])
            print(f"   ✅ Classifier loaded: {type(clf).__name__}")
            if hasattr(clf, 'classes_'):
                print(f"      Classes: {clf.classes_}")
                print(f"      Num classes: {len(clf.classes_)}")
        except Exception as e:
            print(f"   ❌ Error loading classifier: {e}")

print("\n" + "=" * 60)
print("✅ Verification complete!")
print("=" * 60)

