"""
Chương 4: Triển khai hệ thống
"""
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from utils import add_heading, add_paragraph, add_page_break

def create_chapter4(document):
    """Tạo Chương 4: Triển khai hệ thống"""
    add_heading(document, "CHƯƠNG 4: TRIỂN KHAI HỆ THỐNG", level=1)
    
    # 4.1 Công nghệ sử dụng
    add_heading(document, "4.1. Công nghệ sử dụng", level=2)
    
    add_heading(document, "4.1.1. Backend Technologies", level=3)
    content_4_1_1 = """**Node.js và Express.js:**
- Node.js: Môi trường runtime JavaScript phía server
- Express.js: Framework web nhanh, tối giản cho Node.js
- Ưu điểm: Hiệu năng cao, hệ sinh thái phong phú, dễ mở rộng

**Database:**
- PostgreSQL: Hệ quản trị cơ sở dữ liệu quan hệ
- Redis: In-memory data store cho caching và session management
- Ưu điểm: Độ tin cậy cao, hỗ trợ transactions, hiệu năng tốt

**Authentication & Security:**
- JWT (JSON Web Tokens): Xác thực người dùng
- bcrypt: Mã hóa mật khẩu
- Helmet.js: Bảo mật HTTP headers
- CORS: Xử lý Cross-Origin Resource Sharing

**API Integration:**
- Axios: HTTP client cho việc gọi API
- Cheerio: Web scraping (nếu cần)
- Rate limiting: Giới hạn số lượng request

**Background Jobs:**
- Bull: Queue management với Redis
- Node-cron: Lập lịch các tác vụ định kỳ"""
    add_paragraph(document, content_4_1_1)
    
    add_heading(document, "4.1.2. Frontend Technologies", level=3)
    content_4_1_2 = """**React:**
- React 18+: Thư viện JavaScript cho xây dựng giao diện người dùng
- React Router: Điều hướng trong ứng dụng
- React Hooks: Quản lý state và lifecycle

**State Management:**
- Redux Toolkit: Quản lý state toàn cục
- React Context API: Quản lý state cục bộ
- React Query: Quản lý server state và caching

**UI Framework:**
- Material-UI (MUI) hoặc Ant Design: Component library
- Styled-components hoặc Tailwind CSS: Styling
- React Icons: Icon library

**Build Tools:**
- Vite hoặc Create React App: Build tool và dev server
- ESLint: Code linting
- Prettier: Code formatting"""
    add_paragraph(document, content_4_1_2)
    
    add_heading(document, "4.1.3. DevOps và Deployment", level=3)
    content_4_1_3 = """**Containerization:**
- Docker: Containerization cho ứng dụng
- Docker Compose: Quản lý multi-container applications

**Version Control:**
- Git: Hệ thống quản lý phiên bản
- GitHub/GitLab: Repository hosting

**CI/CD:**
- GitHub Actions hoặc GitLab CI: Tự động hóa build và deploy
- Automated testing: Unit tests, integration tests

**Monitoring:**
- PM2: Process manager cho Node.js
- Winston: Logging library
- Sentry: Error tracking và monitoring"""
    add_paragraph(document, content_4_1_3)
    
    # 4.2 Thiết kế Backend
    add_heading(document, "4.2. Thiết kế Backend", level=2)
    
    add_heading(document, "4.2.1. Cấu trúc API", level=3)
    content_4_2_1 = """**API Endpoints chính:**

**Authentication:**
- POST /api/auth/register - Đăng ký người dùng mới
- POST /api/auth/login - Đăng nhập
- POST /api/auth/logout - Đăng xuất
- GET /api/auth/me - Lấy thông tin người dùng hiện tại

**Products:**
- GET /api/products/search - Tìm kiếm sản phẩm
- GET /api/products/:id - Lấy chi tiết sản phẩm
- GET /api/products/compare - So sánh sản phẩm
- GET /api/products/trending - Sản phẩm đang thịnh hành

**Price Tracking:**
- POST /api/trackers - Thêm sản phẩm vào danh sách theo dõi
- GET /api/trackers - Lấy danh sách theo dõi của người dùng
- DELETE /api/trackers/:id - Xóa khỏi danh sách theo dõi
- GET /api/trackers/:id/history - Lịch sử thay đổi giá

**Favorites:**
- POST /api/favorites - Thêm vào danh sách yêu thích
- GET /api/favorites - Lấy danh sách yêu thích
- DELETE /api/favorites/:id - Xóa khỏi danh sách yêu thích

**Recommendations:**
- GET /api/recommendations - Lấy gợi ý sản phẩm
- GET /api/recommendations/similar/:id - Sản phẩm tương tự"""
    add_paragraph(document, content_4_2_1)
    
    add_heading(document, "4.2.2. Xử lý dữ liệu", level=3)
    content_4_2_2 = """**Tích hợp với Shopee API:**
- Sử dụng Shopee Open Platform API
- Xử lý authentication và authorization
- Rate limiting để tránh vượt quá giới hạn API
- Cache kết quả để giảm số lượng request
- Xử lý lỗi và retry mechanism

**Tích hợp với TikTok Shop API:**
- Sử dụng TikTok Shop API
- Xử lý OAuth 2.0 authentication
- Đồng bộ dữ liệu sản phẩm
- Xử lý webhook cho real-time updates

**Chuẩn hóa dữ liệu:**
- Tạo data model chung cho sản phẩm từ các nền tảng
- Mapping dữ liệu từ format của từng nền tảng sang format chuẩn
- Xử lý các trường hợp thiếu dữ liệu
- Validation và sanitization dữ liệu"""
    add_paragraph(document, content_4_2_2)
    
    add_heading(document, "4.2.3. Background Services", level=3)
    content_4_2_3 = """**Price Update Service:**
- Chạy định kỳ (mỗi giờ hoặc mỗi 30 phút)
- Lấy giá mới từ các nền tảng
- So sánh với giá cũ
- Gửi thông báo nếu có thay đổi
- Lưu lịch sử thay đổi giá

**Recommendation Engine Service:**
- Phân tích hành vi người dùng
- Cập nhật mô hình gợi ý
- Tính toán điểm số gợi ý
- Lưu kết quả vào database

**Data Sync Service:**
- Đồng bộ dữ liệu sản phẩm từ các nền tảng
- Cập nhật thông tin sản phẩm
- Xóa sản phẩm không còn tồn tại"""
    add_paragraph(document, content_4_2_3)
    
    # 4.3 Thiết kế Frontend
    add_heading(document, "4.3. Thiết kế Frontend", level=2)
    
    add_heading(document, "4.3.1. Giao diện người dùng", level=3)
    content_4_3_1 = """**Các trang chính:**

1. **Trang chủ (Home):**
   - Tìm kiếm sản phẩm
   - Sản phẩm nổi bật
   - Gợi ý sản phẩm
   - Sản phẩm đang theo dõi

2. **Trang tìm kiếm (Search):**
   - Thanh tìm kiếm
   - Bộ lọc (giá, nền tảng, đánh giá)
   - Kết quả tìm kiếm dạng grid/list
   - Phân trang

3. **Trang chi tiết sản phẩm (Product Detail):**
   - Hình ảnh sản phẩm
   - Thông tin chi tiết
   - Giá cả và khuyến mãi
   - Đánh giá và bình luận
   - Nút so sánh, theo dõi, yêu thích

4. **Trang so sánh (Compare):**
   - So sánh nhiều sản phẩm
   - Bảng so sánh các thuộc tính
   - Biểu đồ giá cả

5. **Trang theo dõi giá (Price Tracker):**
   - Danh sách sản phẩm đang theo dõi
   - Biểu đồ thay đổi giá
   - Thông báo giá

6. **Trang yêu thích (Favorites):**
   - Danh sách sản phẩm yêu thích
   - Quản lý danh sách

7. **Trang cá nhân (Profile):**
   - Thông tin cá nhân
   - Lịch sử tìm kiếm
   - Cài đặt thông báo"""
    add_paragraph(document, content_4_3_1)
    
    add_heading(document, "4.3.2. Trải nghiệm người dùng (UX/UI)", level=3)
    content_4_3_2 = """**Nguyên tắc thiết kế:**

1. **User-Centered Design:**
   - Tập trung vào nhu cầu và mục tiêu của người dùng
   - Thiết kế dựa trên nghiên cứu người dùng
   - Testing với người dùng thực tế

2. **Responsive Design:**
   - Tối ưu cho desktop (1920x1080, 1366x768)
   - Tối ưu cho tablet (768x1024)
   - Tối ưu cho mobile (375x667, 414x896)
   - Breakpoints: Mobile (< 768px), Tablet (768-1024px), Desktop (> 1024px)

3. **Accessibility:**
   - Tuân thủ WCAG 2.1 guidelines
   - Hỗ trợ keyboard navigation
   - Alt text cho hình ảnh
   - Contrast ratio đạt chuẩn

4. **Performance:**
   - Lazy loading cho hình ảnh
   - Code splitting
   - Caching và memoization
   - Optimistic UI updates

5. **Visual Design:**
   - Color scheme nhất quán
   - Typography rõ ràng, dễ đọc
   - Spacing và layout hợp lý
   - Iconography nhất quán"""
    add_paragraph(document, content_4_3_2)
    
    # 4.4 Các mô hình hỗ trợ
    add_heading(document, "4.4. Các mô hình hỗ trợ", level=2)
    
    add_heading(document, "4.4.1. Mô hình PhoBERT cho Phân tích Cảm xúc", level=3)
    
    content_4_4_0 = """**Giới thiệu về PhoBERT:**

PhoBERT (Vietnamese BERT) là mô hình ngôn ngữ được pre-train dựa trên kiến trúc BERT, được phát triển đặc biệt cho tiếng Việt. Mô hình được xây dựng bởi VinAI Research và được công bố trong bài báo "PhoBERT: Pre-trained language models for Vietnamese" (2020).

**Đặc điểm nổi bật của PhoBERT:**

1. **Pre-training trên dữ liệu tiếng Việt lớn:**
   - Được pre-train trên 20GB văn bản tiếng Việt từ Wikipedia và các nguồn tin tức
   - Sử dụng WordPiece tokenization phù hợp với đặc thù tiếng Việt
   - Hỗ trợ cả chữ hoa và chữ thường

2. **Kiến trúc Transformer:**
   - Dựa trên kiến trúc BERT-base (12 layers, 768 hidden dimensions, 12 attention heads)
   - Sử dụng masked language modeling (MLM) và next sentence prediction (NSP)
   - Embedding dimension: 768

3. **Ưu điểm:**
   - Hiểu sâu ngữ nghĩa tiếng Việt
   - Xử lý tốt các từ ghép, từ láy đặc trưng của tiếng Việt
   - Hiệu suất cao trong các tác vụ NLP tiếng Việt

**Xây dựng mô hình PhoBERT cho phân loại cảm xúc:**

Trong hệ thống này, PhoBERT được sử dụng để phân tích cảm xúc trong các đánh giá sản phẩm từ người dùng, giúp xác định đánh giá là tích cực hay tiêu cực.

**Kiến trúc mô hình:**

Mô hình được xây dựng bằng cách thêm một lớp phân loại (classifier) lên trên PhoBERT backbone:

1. **PhoBERT Backbone**: Lấy embedding từ `vinai/phobert-base`
2. **Pooling Layer**: Lấy vector đại diện từ token [CLS] (first token)
3. **Dropout Layer**: Regularization để tránh overfitting
4. **Classifier Layer**: Linear layer để phân loại (2 hoặc 3 classes)

**Code triển khai:**

```python
import torch
import torch.nn as nn
from transformers import AutoModel, AutoTokenizer

class PhoBERTForSequenceClassification(nn.Module):
    def __init__(
        self, 
        model_name="vinai/phobert-base", 
        num_labels=2, 
        dropout=0.1, 
        freeze_backbone=False
    ):
        super().__init__()
        # Load PhoBERT backbone
        self.backbone = AutoModel.from_pretrained(model_name)
        
        # Freeze backbone nếu cần (transfer learning)
        if freeze_backbone:
            for p in self.backbone.parameters():
                p.requires_grad = False
        
        # Lấy hidden size từ config
        hidden_size = self.backbone.config.hidden_size
        
        # Dropout layer
        self.dropout = nn.Dropout(dropout)
        
        # Classifier layer
        self.classifier = nn.Linear(hidden_size, num_labels)
    
    def forward(self, input_ids=None, attention_mask=None, labels=None):
        # Forward qua PhoBERT
        outputs = self.backbone(
            input_ids=input_ids, 
            attention_mask=attention_mask
        )
        
        # Lấy embedding từ token [CLS] (first token)
        pooled_output = outputs.last_hidden_state[:, 0]
        
        # Apply dropout
        pooled_output = self.dropout(pooled_output)
        
        # Classification
        logits = self.classifier(pooled_output)
        
        # Tính loss nếu có labels
        if labels is not None:
            loss = nn.functional.cross_entropy(logits, labels)
            return {"loss": loss, "logits": logits}
        
        return {"logits": logits}
```

**Quá trình training:**

1. **Tiền xử lý dữ liệu:**
   - Chuẩn hóa văn bản tiếng Việt
   - Tokenization bằng PhoBERT tokenizer
   - Padding và truncation để đồng nhất độ dài

2. **Training process:**
   - Fine-tuning PhoBERT trên dataset đánh giá sản phẩm
   - Sử dụng learning rate nhỏ (2e-5 đến 5e-5)
   - Batch size: 16-32
   - Epochs: 3-5
   - Optimizer: AdamW với weight decay

3. **Evaluation:**
   - Metrics: Accuracy, Precision, Recall, F1-Score
   - Validation trên tập test riêng biệt

**Kết quả đạt được:**
- Accuracy: ~85-90%
- F1-Score: ~0.85-0.90
- Hỗ trợ phân loại 2 hoặc 3 classes (Tích cực/Tiêu cực hoặc Tích cực/Trung tính/Tiêu cực)"""
    
    add_paragraph(document, content_4_4_0)
    
    add_heading(document, "4.4.2. Recommendation System", level=3)
    content_4_4_1 = """**Phương pháp gợi ý:**

1. **Collaborative Filtering:**
   - Phân tích hành vi của người dùng tương tự
   - Sử dụng thuật toán User-Based hoặc Item-Based
   - Matrix factorization techniques

2. **Content-Based Filtering:**
   - Phân tích đặc điểm của sản phẩm
   - So sánh với sản phẩm người dùng đã xem/thích
   - Sử dụng TF-IDF hoặc word embeddings

3. **Hybrid Approach:**
   - Kết hợp Collaborative và Content-Based
   - Weighted combination
   - Ensemble methods

**Implementation:**
- Sử dụng thư viện như scikit-learn, TensorFlow
- Xử lý dữ liệu với pandas, numpy
- Lưu trữ mô hình và kết quả trong database
- Cập nhật mô hình định kỳ"""
    add_paragraph(document, content_4_4_1)
    
    add_heading(document, "4.4.3. Data Model", level=3)
    content_4_4_2 = """**Cấu trúc dữ liệu:**

**Product Model:**
```javascript
{
  id: string,
  name: string,
  description: string,
  price: number,
  originalPrice: number,
  discount: number,
  platform: 'shopee' | 'tiktok',
  sellerId: string,
  sellerName: string,
  rating: number,
  reviewCount: number,
  imageUrls: string[],
  category: string,
  tags: string[],
  url: string,
  createdAt: Date,
  updatedAt: Date
}
```

**User Model:**
```javascript
{
  id: string,
  username: string,
  email: string,
  passwordHash: string,
  preferences: {
    platforms: string[],
    categories: string[],
    priceRange: { min: number, max: number }
  },
  createdAt: Date
}
```

**Price History Model:**
```javascript
{
  id: string,
  productId: string,
  price: number,
  discount: number,
  recordedAt: Date
}
```"""
    add_paragraph(document, content_4_4_2)
    
    # 4.5 Demo chức năng chính
    add_heading(document, "4.5. Code mẫu quan trọng", level=2)
    
    add_heading(document, "4.5.1. Backend API - Tìm kiếm sản phẩm", level=3)
    content_4_5_1 = """**Endpoint: GET /api/products/search**

```javascript
// routes/products.js
router.get('/search', async (req, res) => {
  try {
    const { query, platform, minPrice, maxPrice, page = 1, limit = 20 } = req.query;
    
    // Validate input
    if (!query || query.trim().length === 0) {
      return res.status(400).json({ 
        success: false, 
        error: 'Query parameter is required' 
      });
    }
    
    // Search from multiple platforms
    const searchPromises = [];
    
    if (!platform || platform === 'shopee') {
      searchPromises.push(
        shopeeService.searchProducts(query, { page, limit })
      );
    }
    
    if (!platform || platform === 'tiktok') {
      searchPromises.push(
        tiktokService.searchProducts(query, { page, limit })
      );
    }
    
    // Execute searches in parallel
    const results = await Promise.allSettled(searchPromises);
    
    // Combine and normalize results
    let products = [];
    results.forEach((result, index) => {
      if (result.status === 'fulfilled') {
        const normalized = normalizeProducts(result.value, 
          index === 0 ? 'shopee' : 'tiktok');
        products = products.concat(normalized);
      }
    });
    
    // Apply filters
    if (minPrice) {
      products = products.filter(p => p.price >= parseFloat(minPrice));
    }
    if (maxPrice) {
      products = products.filter(p => p.price <= parseFloat(maxPrice));
    }
    
    // Sort by relevance/price
    products.sort((a, b) => b.relevance - a.relevance);
    
    res.json({
      success: true,
      data: {
        products,
        total: products.length,
        page: parseInt(page),
        limit: parseInt(limit)
      }
    });
  } catch (error) {
    console.error('Search error:', error);
    res.status(500).json({ 
      success: false, 
      error: 'Internal server error' 
    });
  }
});
```"""
    add_paragraph(document, content_4_5_1)
    
    add_heading(document, "4.5.2. Backend API - Theo dõi giá cả", level=3)
    content_4_5_2 = """**Endpoint: POST /api/trackers**

```javascript
// routes/trackers.js
router.post('/', authenticate, async (req, res) => {
  try {
    const { productId, targetPrice } = req.body;
    const userId = req.user.id;
    
    // Validate input
    if (!productId) {
      return res.status(400).json({ 
        success: false, 
        error: 'Product ID is required' 
      });
    }
    
    // Check if product exists
    const product = await Product.findById(productId);
    if (!product) {
      return res.status(404).json({ 
        success: false, 
        error: 'Product not found' 
      });
    }
    
    // Check if already tracking
    const existing = await PriceTracker.findOne({
      userId,
      productId,
      isActive: true
    });
    
    if (existing) {
      return res.status(400).json({ 
        success: false, 
        error: 'Already tracking this product' 
      });
    }
    
    // Create tracker
    const tracker = await PriceTracker.create({
      userId,
      productId,
      targetPrice: targetPrice || null,
      currentPrice: product.price,
      isActive: true
    });
    
    // Add to background job queue
    await priceTrackingQueue.add('track', {
      trackerId: tracker.id,
      productId,
      platform: product.platform
    });
    
    res.status(201).json({
      success: true,
      data: tracker
    });
  } catch (error) {
    console.error('Create tracker error:', error);
    res.status(500).json({ 
      success: false, 
      error: 'Internal server error' 
    });
  }
});
```"""
    add_paragraph(document, content_4_5_2)
    
    add_heading(document, "4.5.3. Background Job - Cập nhật giá", level=3)
    content_4_5_3 = """**Background Job: Price Update Service**

```javascript
// services/priceTrackingService.js
const Bull = require('bull');
const priceTrackingQueue = new Bull('price-tracking', {
  redis: { host: 'localhost', port: 6379 }
});

// Process job
priceTrackingQueue.process('track', async (job) => {
  const { trackerId, productId, platform } = job.data;
  
  try {
    // Get current price from platform
    let currentPrice;
    if (platform === 'shopee') {
      currentPrice = await shopeeService.getProductPrice(productId);
    } else if (platform === 'tiktok') {
      currentPrice = await tiktokService.getProductPrice(productId);
    }
    
    // Get tracker
    const tracker = await PriceTracker.findById(trackerId);
    if (!tracker || !tracker.isActive) {
      return { success: false, reason: 'Tracker not found or inactive' };
    }
    
    // Save price history
    await PriceHistory.create({
      productId,
      price: currentPrice,
      recordedAt: new Date()
    });
    
    // Check if price changed
    const priceChanged = Math.abs(currentPrice - tracker.currentPrice) > 0.01;
    const priceDropped = currentPrice < tracker.currentPrice;
    const reachedTarget = tracker.targetPrice && 
                         currentPrice <= tracker.targetPrice;
    
    // Update tracker
    tracker.currentPrice = currentPrice;
    tracker.lastChecked = new Date();
    await tracker.save();
    
    // Send notification if needed
    if (priceChanged || reachedTarget) {
      await notificationService.send({
        userId: tracker.userId,
        type: reachedTarget ? 'target_reached' : 'price_changed',
        data: {
          productId,
          oldPrice: tracker.currentPrice,
          newPrice: currentPrice,
          targetPrice: tracker.targetPrice
        }
      });
    }
    
    return { 
      success: true, 
      priceChanged, 
      priceDropped, 
      reachedTarget 
    };
  } catch (error) {
    console.error('Price tracking error:', error);
    throw error;
  }
});

// Schedule periodic checks (every hour)
setInterval(async () => {
  const activeTrackers = await PriceTracker.find({ isActive: true });
  
  for (const tracker of activeTrackers) {
    await priceTrackingQueue.add('track', {
      trackerId: tracker.id,
      productId: tracker.productId,
      platform: tracker.product.platform
    }, {
      delay: Math.random() * 60000 // Random delay 0-60s to avoid rate limit
    });
  }
}, 3600000); // Every hour
```"""
    add_paragraph(document, content_4_5_3)
    
    add_heading(document, "4.5.4. Frontend Component - Product Card", level=3)
    content_4_5_4 = """**React Component: ProductCard**

```jsx
// components/ProductCard.jsx
import React, { useState } from 'react';
import { Card, Button, Tag, Tooltip } from 'antd';
import { HeartOutlined, HeartFilled, CompareArrowsOutlined } from '@ant-design/icons';
import { useDispatch, useSelector } from 'react-redux';
import { addToFavorites, removeFromFavorites } from '../store/slices/favoritesSlice';
import { addToCompare } from '../store/slices/compareSlice';

const ProductCard = ({ product }) => {
  const dispatch = useDispatch();
  const favorites = useSelector(state => state.favorites.items);
  const isFavorite = favorites.some(fav => fav.id === product.id);
  
  const [loading, setLoading] = useState(false);
  
  const handleFavorite = async () => {
    setLoading(true);
    try {
      if (isFavorite) {
        await dispatch(removeFromFavorites(product.id)).unwrap();
      } else {
        await dispatch(addToFavorites(product)).unwrap();
      }
    } catch (error) {
      console.error('Favorite error:', error);
    } finally {
      setLoading(false);
    }
  };
  
  const handleCompare = () => {
    dispatch(addToCompare(product));
  };
  
  const formatPrice = (price) => {
    return new Intl.NumberFormat('vi-VN', {
      style: 'currency',
      currency: 'VND'
    }).format(price);
  };
  
  return (
    <Card
      hoverable
      style={{ width: 280, margin: '10px' }}
      cover={
        <img
          alt={product.name}
          src={product.imageUrls[0]}
          style={{ height: 200, objectFit: 'cover' }}
        />
      }
      actions={[
        <Tooltip title={isFavorite ? 'Bỏ yêu thích' : 'Thêm yêu thích'}>
          <Button
            type="text"
            icon={isFavorite ? <HeartFilled style={{ color: 'red' }} /> : <HeartOutlined />}
            onClick={handleFavorite}
            loading={loading}
          />
        </Tooltip>,
        <Tooltip title="So sánh">
          <Button
            type="text"
            icon={<CompareArrowsOutlined />}
            onClick={handleCompare}
          />
        </Tooltip>
      ]}
    >
      <Card.Meta
        title={
          <div>
            <div style={{ fontSize: '14px', marginBottom: '8px' }}>
              {product.name}
            </div>
            <Tag color={product.platform === 'shopee' ? 'orange' : 'blue'}>
              {product.platform.toUpperCase()}
            </Tag>
          </div>
        }
        description={
          <div>
            <div style={{ fontSize: '18px', fontWeight: 'bold', color: '#f5222d' }}>
              {formatPrice(product.price)}
            </div>
            {product.originalPrice > product.price && (
              <div style={{ fontSize: '12px', textDecoration: 'line-through', color: '#999' }}>
                {formatPrice(product.originalPrice)}
              </div>
            )}
            <div style={{ marginTop: '8px' }}>
              ⭐ {product.rating} ({product.reviewCount} đánh giá)
            </div>
          </div>
        }
      />
    </Card>
  );
};

export default ProductCard;
```"""
    add_paragraph(document, content_4_5_4)
    
    add_heading(document, "4.6. Demo chức năng chính", level=2)
    
    content_4_5 = """**4.6.1. Chức năng tìm kiếm:**
- Người dùng nhập từ khóa vào thanh tìm kiếm
- Hệ thống tìm kiếm trên cả Shopee và TikTok Shop
- Hiển thị kết quả với hình ảnh, tên, giá, đánh giá
- Có thể lọc theo giá, nền tảng, đánh giá
- Click vào sản phẩm để xem chi tiết

**4.6.2. Chức năng so sánh:**
- Chọn nhiều sản phẩm để so sánh
- Hiển thị bảng so sánh các thuộc tính: giá, đánh giá, người bán
- Biểu đồ so sánh giá cả
- Có thể thêm/xóa sản phẩm khỏi danh sách so sánh

**4.6.3. Chức năng theo dõi giá:**
- Thêm sản phẩm vào danh sách theo dõi
- Đặt giá mục tiêu (nếu muốn)
- Nhận thông báo khi giá thay đổi
- Xem biểu đồ lịch sử thay đổi giá
- Quản lý danh sách theo dõi

**4.6.4. Chức năng gợi ý:**
- Hiển thị gợi ý trên trang chủ
- Gợi ý dựa trên lịch sử xem/tìm kiếm
- Gợi ý sản phẩm tương tự
- Gợi ý sản phẩm phổ biến

*(Lưu ý: Screenshots và demo video sẽ được chèn vào báo cáo)*"""
    add_paragraph(document, content_4_5)
    
    add_page_break(document)

