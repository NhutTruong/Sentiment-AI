# 🔧 Hướng Dẫn Sửa Lỗi UTF-8 Encoding

## Vấn Đề

Text tiếng Việt bị hiển thị sai (ví dụ: "Sản phẩm quá t?" thay vì "Sản phẩm quá tốt") do SQL Server đang sử dụng `VARCHAR`/`TEXT` thay vì `NVARCHAR`/`NTEXT` (Unicode).

## Giải Pháp

### Bước 1: Cập nhật Database Schema

Chạy script để chuyển đổi các columns sang Unicode types:

```bash
cd "Đồ án nhóm"
python -m backend.fix_utf8_database
```

Script này sẽ:
- Chuyển `VARCHAR` → `NVARCHAR` 
- Chuyển `TEXT` → `NTEXT`
- Áp dụng cho các columns: `text`, `text_preview`, `verdict`, `sentiment_category`, `confidence_level`, `label`, `result_data`

### Bước 2: Restart Server

Sau khi chạy script, restart server:

```bash
python -m backend.app_api
```

### Bước 3: Xóa Dữ Liệu Cũ (Tùy chọn)

Nếu dữ liệu cũ vẫn bị lỗi, bạn có thể xóa và tạo lại:

**Cách 1: Xóa qua SQL Server Management Studio**
```sql
DELETE FROM sentiment_history;
```

**Cách 2: Xóa qua API (nếu đã đăng nhập)**
- Vào trang History
- Click "Xóa toàn bộ"

### Bước 4: Test Lại

1. Phân tích text mới: "Sản phẩm này rất tốt, tôi rất hài lòng"
2. Kiểm tra xem text có hiển thị đúng không

## Lưu Ý

- **Dữ liệu mới** sẽ được lưu đúng UTF-8 sau khi chạy script
- **Dữ liệu cũ** có thể vẫn bị lỗi nếu đã bị lưu sai encoding từ trước
- Nếu cần giữ dữ liệu cũ, có thể cần migrate dữ liệu thủ công

## Kiểm Tra

Sau khi fix, kiểm tra bằng SQL:

```sql
SELECT TOP 5 
    text_preview, 
    verdict, 
    sentiment_category 
FROM sentiment_history 
ORDER BY created_at DESC;
```

Text phải hiển thị đúng tiếng Việt.

