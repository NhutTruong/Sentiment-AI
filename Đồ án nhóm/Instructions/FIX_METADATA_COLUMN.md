# 🔧 Fix: SQLAlchemy Reserved Attribute 'metadata'

## Vấn Đề
```
sqlalchemy.exc.InvalidRequestError: Attribute name 'metadata' is reserved when using the Declarative API
```

## Nguyên Nhân
SQLAlchemy sử dụng `metadata` như một reserved attribute trong Declarative API để quản lý table metadata. Không thể dùng tên này cho column.

## Giải Pháp
Đã đổi tên column từ `metadata` thành `metadata_json` trong:

1. ✅ `backend/models.py` - Model definition
2. ✅ `backend/notifications_endpoints.py` - Pydantic schema
3. ✅ `alembic/versions/0004_add_security_and_notifications.py` - Migration file

## Nếu Database Đã Tạo

Nếu bạn đã chạy migration và table đã có column `metadata`, cần rename:

### SQL Server:
```sql
EXEC sp_rename 'notifications.metadata', 'metadata_json', 'COLUMN';
```

### SQLite:
```sql
-- SQLite không support rename column trực tiếp
-- Cần tạo table mới và copy data
```

### Hoặc tạo migration mới:
```python
# alembic/versions/0005_rename_metadata_column.py
def upgrade():
    op.alter_column('notifications', 'metadata', new_column_name='metadata_json')

def downgrade():
    op.alter_column('notifications', 'metadata_json', new_column_name='metadata')
```

## Verify

Sau khi fix, server sẽ khởi động thành công:
```bash
python -m backend.app_api
```

Không còn lỗi `InvalidRequestError`.

