# Hướng dẫn tạo RAG Index

## Vấn đề: "No RAG index loaded on startup"

Khi bạn thấy log `No RAG index loaded on startup`, điều này có nghĩa là chưa có RAG index được tạo. RAG index cần thiết để chatbot có thể tìm kiếm thông tin từ hệ thống.

## Cách tạo RAG Index

### Option 1: Tạo từ Database (Complaints)

Nếu bạn có dữ liệu complaints trong database:

```bash
# Sử dụng curl
curl -X POST "http://localhost:8000/rag/index" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "source": "db",
    "name": "default",
    "enqueue": false
  }'
```

### Option 2: Tạo từ danh sách documents

```bash
curl -X POST "http://localhost:8000/rag/index" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "source": "list",
    "name": "default",
    "docs": [
      {"id": "1", "text": "Hệ thống Sentiview hỗ trợ phân tích cảm xúc tiếng Việt"},
      {"id": "2", "text": "Bạn có thể phân tích đánh giá Shopee bằng cách dán URL sản phẩm"},
      {"id": "3", "text": "PhoBERT là mô hình AI chính được sử dụng để phân tích sentiment"}
    ],
    "enqueue": false
  }'
```

### Option 3: Tạo bằng background job (khuyến nghị cho dữ liệu lớn)

```bash
curl -X POST "http://localhost:8000/rag/index" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "source": "db",
    "name": "default",
    "enqueue": true
  }'
```

Sau đó kiểm tra job status:
```bash
curl "http://localhost:8000/jobs/{job_id}/status"
```

## Sử dụng Swagger UI

1. Truy cập: `http://localhost:8000/docs`
2. Tìm endpoint `POST /rag/index`
3. Click "Try it out"
4. Điền thông tin:
   - `source`: "db" hoặc "list"
   - `name`: "default" (hoặc tên khác)
   - `docs`: (nếu source = "list")
   - `enqueue`: true/false
5. Click "Execute"

## Kiểm tra Index đã được tạo

Sau khi tạo index, khởi động lại server và bạn sẽ thấy:
```
✓ RAG index loaded on startup: default with X documents
```

Thay vì:
```
ℹ️ No RAG index found. Create one using POST /rag/index endpoint
```

## Vị trí lưu Index

Index được lưu tại: `Đồ án nhóm/AI_models/indexes/`

Các file:
- `default_meta.json` - Metadata của index
- `default.index` hoặc `default_embs.npy` - Embeddings
- `default_docs.json` - Documents text

## Lưu ý

- Index sẽ được tự động load khi server khởi động
- Nếu có nhiều dữ liệu (>1000 documents), nên dùng `enqueue: true` để chạy background job
- Index name mặc định là "default", bạn có thể tạo nhiều index với tên khác nhau

