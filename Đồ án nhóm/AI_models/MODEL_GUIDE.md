Model artifacts guide

Place trained model files and vectorizers into `AI_models/outputs/` directory. Expected filenames:

- `tfidf_vectorizer.pkl` — TF-IDF vectorizer for lightweight sentiment
- `logreg_model.pkl` — sklearn classifier for lightweight sentiment
- `best_bilstm.pt` — BiLSTM PyTorch checkpoint (if used)
- `best_phobert.pt` — PhoBERT PyTorch checkpoint (if used)

Use `python backend/model_utils.py` to verify presence of artifacts. For production, store these files in a secure artifact store and deploy them to the server's `AI_models/outputs/` directory during release.
