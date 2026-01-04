# ✅ Model Verification Guide

## 🔍 Kiểm Tra Model Loading

### 1. Chạy Script Kiểm Tra
```powershell
cd "Đồ án nhóm"
python backend/check_model_loading.py
```

Script này sẽ:
- ✅ Kiểm tra tất cả model files trong `AI_models/outputs/`
- ✅ Inspect checkpoint để detect `num_labels`
- ✅ Verify sklearn models
- ✅ Hiển thị thông tin chi tiết về checkpoints

### 2. Kiểm Tra Model Paths

**PhoBERT:**
- Path: `AI_models/outputs/best_phobert.pt`
- Auto-detects `num_labels` từ checkpoint

**BiLSTM:**
- Path: `AI_models/outputs/best_bilstm.pt`
- Auto-detects `num_labels` từ checkpoint
- Requires `src/models/bilstm.py` (at `D:\Sentiment\src\`)

**Sklearn:**
- TF-IDF: `AI_models/outputs/tfidf_vectorizer.pkl`
- Classifier: `AI_models/outputs/logreg_model.pkl`

## 🔧 Sửa Lỗi Model Loading

### Lỗi: `num_labels` không đúng
**Đã fix:** Tự động detect từ checkpoint:
- Kiểm tra `fc.weight` hoặc `fc.bias` shape
- Kiểm tra metadata `num_labels` trong checkpoint
- Support cả 2 và 3 labels

### Lỗi: BiLSTM class not found
**Đã fix:** 
- Tự động thêm `D:\Sentiment\src\` vào Python path
- Fallback về PhoBERT architecture nếu không tìm thấy

### Lỗi: Checkpoint path sai
**Đã fix:**
- Sử dụng `model_utils.OUTPUTS` để tìm đúng path
- Support multiple locations: `backend/outputs`, `AI_models/outputs`, `outputs`

## 📊 Model Selector

Frontend có 3 options:
1. **PhoBERT** (đã train) - Khuyến nghị ⭐
2. **BiLSTM** (đã train)
3. **Sklearn Classifier** (TF-IDF + Logistic Regression)

## ✅ Verification Checklist

- [ ] Chạy `check_model_loading.py` - tất cả models found
- [ ] Test PhoBERT - kết quả đúng
- [ ] Test BiLSTM - kết quả đúng
- [ ] Test Sklearn - kết quả đúng
- [ ] Frontend model selector hoạt động
- [ ] Backend logs hiển thị đúng num_labels

## 🐛 Troubleshooting

### Model không load được
1. Kiểm tra file tồn tại: `python backend/check_model_loading.py`
2. Kiểm tra num_labels: Xem logs khi load model
3. Kiểm tra checkpoint format: Có thể cần adjust code

### Kết quả dự đoán không đúng
1. Kiểm tra num_labels có đúng không
2. Kiểm tra label mapping (NEGATIVE/POSITIVE vs 0/1)
3. Test với sample text đã biết kết quả
4. So sánh với kết quả training

### BiLSTM không load
1. Kiểm tra `D:\Sentiment\src\models\bilstm.py` tồn tại
2. Kiểm tra Python path đã được thêm chưa
3. Xem logs để biết lỗi cụ thể

