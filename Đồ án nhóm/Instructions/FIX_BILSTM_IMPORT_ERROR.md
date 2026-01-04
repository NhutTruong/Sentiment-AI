# 🔧 Fix: BiLSTM Import Error

## Vấn Đề
```
ModuleNotFoundError: No module named 'src.models.bilstm'
RuntimeError: Trained model not available
```

## Nguyên Nhân
File `src/models/bilstm.py` không tồn tại trong project, nhưng hệ thống vẫn cố gắng import khi user chọn engine "bilstm".

## Giải Pháp Đã Áp Dụng

### 1. Improved Error Handling trong `_load_trained_bilstm()`
- ✅ Catch `ImportError` và `ModuleNotFoundError` riêng biệt
- ✅ Return `None, None` thay vì crash
- ✅ Log warning thay vì error

### 2. Automatic Fallback trong `analyze_sentiment_trained()`
- ✅ Tự động fallback về PhoBERT nếu BiLSTM không available
- ✅ Log warning để user biết
- ✅ Không crash, vẫn trả về kết quả

## Code Changes

### `backend/ai_utils.py`

**Before:**
```python
from src.models.bilstm import BiLSTMWithAttention  # Crashes if not found
```

**After:**
```python
try:
    from src.models.bilstm import BiLSTMWithAttention
except (ImportError, ModuleNotFoundError) as e:
    logger.warning(f"BiLSTM model class not found: {e}")
    return None, None
```

**Fallback Logic:**
```python
if engine == "bilstm":
    model, tok = _load_trained_bilstm()
    if model is None or tok is None:
        logger.warning("BiLSTM not available, falling back to PhoBERT")
        engine = "phobert"
        model, tok = _load_trained_phobert()
```

## Kết Quả

✅ **Hệ thống không còn crash** khi BiLSTM không available  
✅ **Tự động fallback** về PhoBERT (model mặc định)  
✅ **User vẫn nhận được kết quả** phân tích  
✅ **Logs rõ ràng** để debug

## Test

1. **Test với engine="bilstm"**:
   ```bash
   curl -X POST http://localhost:8000/sentiment \
     -H "Content-Type: application/json" \
     -d '{"text": "Sản phẩm tốt", "engine": "bilstm"}'
   ```
   - Kết quả: Tự động dùng PhoBERT, không crash

2. **Test với engine="phobert"** (default):
   - Hoạt động bình thường

## Lưu Ý

- BiLSTM engine sẽ không hoạt động cho đến khi:
  1. File `src/models/bilstm.py` được tạo
  2. Class `BiLSTMWithAttention` được implement
  3. Checkpoint `best_bilstm.pt` tồn tại

- Hiện tại, hệ thống sẽ tự động dùng **PhoBERT** (model chính) cho tất cả requests.

## Future Enhancement

Nếu muốn sử dụng BiLSTM:
1. Tạo file `src/models/bilstm.py`
2. Implement class `BiLSTMWithAttention`
3. Đảm bảo checkpoint `best_bilstm.pt` tồn tại
4. Test lại

---

**Status**: ✅ Fixed - System gracefully handles missing BiLSTM model

