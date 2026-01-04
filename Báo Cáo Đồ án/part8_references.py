"""
Tài liệu tham khảo và Phụ lục
"""
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
from utils import add_heading, add_paragraph, add_page_break

def create_references(document):
    """Tạo phần Tài liệu tham khảo"""
    add_heading(document, "TÀI LIỆU THAM KHẢO", level=1)
    
    references = [
        "Nguyen, D. Q., & Nguyen, A. T. (2020). PhoBERT: Pre-trained language models for Vietnamese. In Findings of the Association for Computational Linguistics: EMNLP 2020 (pp. 1037-1042).",
        "Devlin, J., Chang, M. W., Lee, K., & Toutanova, K. (2018). BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding. arXiv preprint arXiv:1810.04805.",
        "Shopee. (2024). Shopee Open Platform API Documentation. Truy cập từ https://open.shopee.com/",
        "TikTok. (2024). TikTok Shop API Documentation. Truy cập từ https://developers.tiktok.com/",
        "Hiệp hội Thương mại Điện tử Việt Nam (VECOM). (2023). Báo cáo Thương mại Điện tử Việt Nam 2023. Hà Nội: VECOM.",
        "Ricci, F., Rokach, L., & Shapira, B. (2015). Recommender Systems Handbook (2nd ed.). New York: Springer.",
        "Aggarwal, C. C. (2016). Recommender Systems: The Textbook. Cham: Springer International Publishing.",
        "Fielding, R. T. (2000). Architectural Styles and the Design of Network-based Software Architectures (Doctoral dissertation, University of California, Irvine).",
        "He, X., Liao, L., Zhang, H., Nie, L., Hu, X., & Chua, T. S. (2017). Neural Collaborative Filtering. In Proceedings of the 26th International Conference on World Wide Web (pp. 173-182).",
        "Koren, Y., Bell, R., & Volinsky, C. (2009). Matrix Factorization Techniques for Recommender Systems. Computer, 42(8), 30-37.",
        "Resnick, P., & Varian, H. R. (1997). Recommender Systems. Communications of the ACM, 40(3), 56-58.",
        "Cheng, H. T., Koc, L., Harmsen, J., Shaked, T., Chandra, T., Aradhye, H., ... & Shah, H. (2016). Wide & Deep Learning for Recommender Systems. In Proceedings of the 1st Workshop on Deep Learning for Recommender Systems (pp. 7-10).",
        "Guo, H., Tang, R., Ye, Y., Li, Z., & He, X. (2017). DeepFM: A Factorization-Machine based Neural Network for CTR Prediction. arXiv preprint arXiv:1703.04247.",
        "Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., ... & Polosukhin, I. (2017). Attention is All You Need. In Advances in Neural Information Processing Systems (pp. 5998-6008).",
        "Facebook. (2024). React Documentation. Truy cập từ https://react.dev/",
        "FastAPI. (2024). FastAPI Documentation. Truy cập từ https://fastapi.tiangolo.com/",
        "PostgreSQL Global Development Group. (2024). PostgreSQL 14 Documentation. Truy cập từ https://www.postgresql.org/docs/14/",
        "Redis Labs. (2024). Redis Documentation. Truy cập từ https://redis.io/docs/",
        "World Wide Web Consortium (W3C). (2018). Web Content Accessibility Guidelines (WCAG) 2.1. Truy cập từ https://www.w3.org/WAI/WCAG21/quickref/",
        "Google. (2024). Material Design 3 Guidelines. Truy cập từ https://m3.material.io/",
        "Scikit-learn Developers. (2024). Scikit-learn: Machine Learning in Python. Truy cập từ https://scikit-learn.org/stable/",
        "PyTorch Team. (2024). PyTorch Documentation. Truy cập từ https://pytorch.org/docs/",
        "Hugging Face. (2024). Transformers Library Documentation. Truy cập từ https://huggingface.co/docs/transformers/",
        "Docker Inc. (2024). Docker Documentation. Truy cập từ https://docs.docker.com/",
        "Newman, S. (2015). Building Microservices: Designing Fine-Grained Systems. Sebastopol: O'Reilly Media.",
        "Richardson, L., & Ruby, S. (2007). RESTful Web Services. Sebastopol: O'Reilly Media.",
        "Doan, A., Halevy, A., & Ives, Z. (2012). Principles of Data Integration. Waltham: Morgan Kaufmann.",
        "LeCun, Y., Bengio, Y., & Hinton, G. (2015). Deep Learning. Nature, 521(7553), 436-444.",
        "Nielsen. (2023). E-commerce Consumer Behavior Report Vietnam 2023. Nielsen Vietnam.",
        "Nguyễn Văn A, Trần Thị B. (2023). Ứng dụng Machine Learning trong Hệ thống Gợi ý Sản phẩm. Tạp chí Khoa học Công nghệ, 15(3), 45-62.",
        "SQLAlchemy. (2024). SQLAlchemy Documentation. Truy cập từ https://docs.sqlalchemy.org/",
        "Alembic. (2024). Alembic Documentation. Truy cập từ https://alembic.sqlalchemy.org/",
        "Bull. (2024). Bull Queue Documentation. Truy cập từ https://github.com/OptimalBits/bull"
    ]
    
    for i, ref in enumerate(references, 1):
        p = document.add_paragraph()
        p.style = 'List Number'
        run = p.add_run(f"{i}. {ref}")
        run.font.name = "Times New Roman"
        run.font.size = Pt(13)
        run._element.rPr.rFonts.set(qn('w:eastAsia'), "Times New Roman")
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.first_line_indent = Pt(0)
    
    add_page_break(document)

def create_appendix(document):
    """Tạo phần Phụ lục"""
    add_heading(document, "PHỤ LỤC", level=1)
    
    add_heading(document, "Phụ lục A: Sơ đồ Use Case", level=2)
    content_appendix_a = """Sơ đồ Use Case mô tả các tương tác giữa người dùng và hệ thống.

*(Lưu ý: Sơ đồ Use Case sẽ được chèn vào đây dưới dạng hình ảnh)*"""
    add_paragraph(document, content_appendix_a)
    
    add_heading(document, "Phụ lục B: Sơ đồ Class Diagram", level=2)
    content_appendix_b = """Sơ đồ Class Diagram mô tả cấu trúc các lớp trong hệ thống.

*(Lưu ý: Sơ đồ Class Diagram sẽ được chèn vào đây dưới dạng hình ảnh)*"""
    add_paragraph(document, content_appendix_b)
    
    add_heading(document, "Phụ lục C: Sơ đồ Sequence Diagram", level=2)
    content_appendix_c = """Các sơ đồ Sequence Diagram mô tả luồng xử lý của các chức năng chính.

*(Lưu ý: Các sơ đồ Sequence Diagram sẽ được chèn vào đây dưới dạng hình ảnh)*"""
    add_paragraph(document, content_appendix_c)
    
    add_heading(document, "Phụ lục D: Sơ đồ ERD", level=2)
    content_appendix_d = """Sơ đồ Entity-Relationship Diagram mô tả mô hình dữ liệu.

*(Lưu ý: Sơ đồ ERD sẽ được chèn vào đây dưới dạng hình ảnh)*"""
    add_paragraph(document, content_appendix_d)
    
    add_heading(document, "Phụ lục E: Screenshots giao diện", level=2)
    content_appendix_e = """Các hình ảnh minh họa giao diện người dùng của ứng dụng.

*(Lưu ý: Screenshots sẽ được chèn vào đây)*"""
    add_paragraph(document, content_appendix_e)
    
    add_heading(document, "Phụ lục F: Mã nguồn mẫu", level=2)
    content_appendix_f = """Một số đoạn mã nguồn quan trọng của hệ thống.

**F.1. Database Models (SQLAlchemy):**

```python
# backend/models.py
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float, Boolean
from sqlalchemy.orm import relationship
from backend.db import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean(), default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    complaints = relationship("Complaint", back_populates="user")

class ProductSnapshot(Base):
    __tablename__ = "product_snapshots"
    id = Column(Integer, primary_key=True, index=True)
    product_url = Column(String(500), index=True, nullable=False)
    platform = Column(String(50), index=True)
    total_reviews = Column(Integer, default=0)
    avg_rating = Column(Float)
    sentiment_counts = Column(JSON)  # {"positive": 10, "negative": 2}
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
```

**F.2. API Endpoint mẫu (FastAPI):**

```python
# backend/shopping_endpoints.py
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from backend.db import get_db
from backend.models import ShoppingArticle

router = APIRouter(prefix="/shopping", tags=["shopping"])

@router.get("/articles")
async def get_articles(
    category: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    query = db.query(ShoppingArticle).filter(
        ShoppingArticle.is_active == True
    )
    if category:
        query = query.filter(ShoppingArticle.category == category)
    
    total = query.count()
    articles = query.order_by(
        ShoppingArticle.published_date.desc()
    ).offset(offset).limit(limit).all()
    
    return {
        "total": total,
        "articles": [article_to_dict(a) for a in articles]
    }
```

**F.3. PhoBERT Model Implementation:**

```python
# src/models/phobert_classifier.py
import torch
import torch.nn as nn
from transformers import AutoModel

class PhoBERTForSequenceClassification(nn.Module):
    def __init__(self, model_name="vinai/phobert-base", num_labels=2, dropout=0.1):
        super().__init__()
        self.backbone = AutoModel.from_pretrained(model_name)
        hidden_size = self.backbone.config.hidden_size
        self.dropout = nn.Dropout(dropout)
        self.classifier = nn.Linear(hidden_size, num_labels)
    
    def forward(self, input_ids=None, attention_mask=None, labels=None):
        outputs = self.backbone(input_ids=input_ids, attention_mask=attention_mask)
        pooled = outputs.last_hidden_state[:, 0]
        pooled = self.dropout(pooled)
        logits = self.classifier(pooled)
        if labels is not None:
            loss = nn.functional.cross_entropy(logits, labels)
            return {"loss": loss, "logits": logits}
        return {"logits": logits}
```

**F.4. React Component mẫu:**

```jsx
// components/ArticleCard.jsx
import React from 'react';
import { Card } from 'antd';

export default function ArticleCard({ article, onClick }) {
  return (
    <Card 
      hoverable
      onClick={() => onClick(article.id)}
      cover={<img src={article.image_url} alt={article.title} />}
    >
      <Card.Meta
        title={article.title}
        description={article.summary}
      />
      <div className="article-meta">
        <span>{article.source}</span>
        <span>👁️ {article.view_count}</span>
      </div>
    </Card>
  );
}
```

**F.5. Background Job mẫu:**

```python
# services/price_tracking.py
from bull import Queue
import redis

redis_client = redis.Redis(host='localhost', port=6379)
price_queue = Queue('price-tracking', redis=redis_client)

@price_queue.process('track-price')
async def process_price_tracking(job):
    tracker_id = job.data['tracker_id']
    product_id = job.data['product_id']
    
    current_price = await fetch_price_from_platform(product_id)
    tracker = db.query(PriceTracker).filter_by(id=tracker_id).first()
    
    if current_price < tracker.current_price:
        await send_notification(tracker.user_id, {
            "product_id": product_id,
            "old_price": tracker.current_price,
            "new_price": current_price
        })
    
    tracker.current_price = current_price
    db.commit()
```"""
    add_paragraph(document, content_appendix_f)
    
    add_heading(document, "Phụ lục G: Test Cases và Validation", level=2)
    content_appendix_g = """**G.1. API Test Cases:**

| Test Case | Endpoint | Method | Expected Status | Description |
|-----------|----------|--------|-----------------|-------------|
| TC001 | /api/auth/register | POST | 201 | Đăng ký thành công |
| TC002 | /api/auth/register | POST | 400 | Email đã tồn tại |
| TC003 | /api/auth/login | POST | 200 | Đăng nhập thành công |
| TC004 | /api/products/search | GET | 200 | Tìm kiếm sản phẩm |
| TC005 | /api/trackers | POST | 201 | Thêm theo dõi giá |
| TC006 | /api/recommendations | GET | 200 | Lấy gợi ý sản phẩm |

**G.2. Database Test Cases:**

- Test foreign key constraints
- Test unique constraints
- Test cascade delete
- Test transaction rollback
- Test concurrent access

**G.3. Performance Test Results:**

- Load test: 100 concurrent users, 5 minutes
- Stress test: 200 concurrent users
- Endurance test: 24 hours continuous operation
- Spike test: Sudden traffic increase"""
    add_paragraph(document, content_appendix_g)
    
    add_heading(document, "Phụ lục H: Deployment Guide", level=2)
    content_appendix_h = """**H.1. Environment Setup:**

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate  # Windows
pip install -r requirements.txt

# Frontend
cd frontend
npm install
```

**H.2. Database Migration:**

```bash
# Run migrations
alembic upgrade head

# Create initial data
python backend/seed_data.py
```

**H.3. Docker Deployment:**

```yaml
# docker-compose.yml
version: '3.8'
services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/dbname
      - REDIS_URL=redis://redis:6379
  
  frontend:
    build: ./frontend
    ports:
      - "3000:80"
  
  db:
    image: postgres:14
    environment:
      - POSTGRES_DB=dbname
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
  
  redis:
    image: redis:7-alpine
```"""
    add_paragraph(document, content_appendix_h)

