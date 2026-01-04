"""
Chương 2: Cơ sở lý thuyết - Phiên bản nâng cao
Bổ sung phân tích sâu về PhoBERT, so sánh với các nghiên cứu khác
"""
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from utils import add_heading, add_paragraph, add_page_break

def create_chapter2_enhanced(document):
    """Tạo Chương 2 với phân tích sâu hơn"""
    add_heading(document, "CHƯƠNG 2: CƠ SỞ LÝ THUYẾT VÀ TÌNH HÌNH NGHIÊN CỨU", level=1)
    
    # 2.1 Tổng quan về thương mại điện tử
    add_heading(document, "2.1. Tổng quan về thương mại điện tử", level=2)
    
    content_2_1 = """Thương mại điện tử (E-commerce) được định nghĩa bởi Tổ chức Thương mại Thế giới (WTO) là việc sản xuất, quảng cáo, bán hàng và phân phối sản phẩm được thực hiện thông qua mạng Internet và các mạng máy tính. Khái niệm này bao gồm cả các hoạt động B2B (Business-to-Business), B2C (Business-to-Consumer), C2C (Consumer-to-Consumer), và các mô hình kết hợp.

**2.1.1. Tình hình phát triển thương mại điện tử tại Việt Nam**

Theo báo cáo của Hiệp hội Thương mại Điện tử Việt Nam (VECOM), thị trường thương mại điện tử Việt Nam đã trải qua giai đoạn tăng trưởng mạnh mẽ:

- **Năm 2020**: 11.8 tỷ USD
- **Năm 2021**: 13.7 tỷ USD (tăng 16%)
- **Năm 2022**: 14.5 tỷ USD (tăng 6%)
- **Năm 2023**: 16 tỷ USD (tăng 10%)
- **Dự kiến 2025**: 49 tỷ USD

Các yếu tố thúc đẩy sự phát triển này bao gồm:
1. Tỷ lệ sử dụng Internet cao (70% dân số)
2. Tỷ lệ sử dụng smartphone cao (95% người dùng Internet)
3. Sự phổ biến của các nền tảng thanh toán điện tử
4. Thay đổi thói quen mua sắm sau đại dịch COVID-19

**2.1.2. Các mô hình thương mại điện tử**

1. **B2C (Business-to-Consumer)**: Doanh nghiệp bán trực tiếp cho người tiêu dùng
   - Ví dụ: Tiki, Sendo Mall
   - Đặc điểm: Kiểm soát chất lượng tốt, giá cả cố định

2. **C2C (Consumer-to-Consumer)**: Người tiêu dùng bán cho người tiêu dùng
   - Ví dụ: Shopee, Lazada
   - Đặc điểm: Đa dạng sản phẩm, giá cả linh hoạt

3. **B2B (Business-to-Business)**: Doanh nghiệp bán cho doanh nghiệp
   - Ví dụ: Alibaba.com
   - Đặc điểm: Khối lượng lớn, giá trị cao

4. **O2O (Online-to-Offline)**: Kết hợp giữa online và offline
   - Ví dụ: Grab, Gojek
   - Đặc điểm: Tích hợp dịch vụ, thanh toán linh hoạt"""
    
    add_paragraph(document, content_2_1)
    
    # 2.2 Giới thiệu Shopee
    add_heading(document, "2.2. Giới thiệu Shopee", level=2)
    
    content_2_2 = """Shopee là nền tảng thương mại điện tử hàng đầu tại Đông Nam Á, được thành lập vào năm 2015 bởi Sea Group (trước đây là Garena). Tại Việt Nam, Shopee đã trở thành ứng dụng mua sắm trực tuyến phổ biến nhất với hơn 50 triệu lượt tải và hàng trăm nghìn người bán.

**2.2.1. Đặc điểm nổi bật**:

1. **Giao diện và trải nghiệm người dùng**:
   - Giao diện đơn giản, dễ sử dụng, tối ưu cho mobile
   - Hỗ trợ tiếng Việt đầy đủ
   - Tích hợp nhiều phương thức thanh toán

2. **Hệ thống khuyến mãi**:
   - Flash sale hàng ngày với giá ưu đãi
   - Voucher và mã giảm giá thường xuyên
   - Chương trình tích điểm và đổi quà

3. **Tính năng đặc biệt**:
   - Livestream bán hàng với tương tác real-time
   - Shopee Games để tăng engagement
   - Shopee Mall với các thương hiệu chính hãng

**2.2.2. Cấu trúc dữ liệu và API**:

Shopee cung cấp Shopee Open Platform API cho phép các nhà phát triển tích hợp:
- **Product API**: Lấy thông tin sản phẩm, danh sách sản phẩm
- **Order API**: Quản lý đơn hàng
- **Logistics API**: Thông tin vận chuyển
- **Shop API**: Thông tin shop và người bán

**Rate Limiting**: 
- 10,000 requests/ngày cho tài khoản developer
- 100 requests/phút cho mỗi endpoint

**2.2.3. Cấu trúc dữ liệu sản phẩm**:

```json
{
  "item_id": "123456789",
  "shop_id": "987654321",
  "item_name": "Tên sản phẩm",
  "item_sku": "SKU-001",
  "currency": "VND",
  "stock": 100,
  "price": 500000,
  "discount_price": 400000,
  "images": ["url1", "url2"],
  "description": "Mô tả sản phẩm",
  "category_id": 1234,
  "brand": "Thương hiệu",
  "item_status": "NORMAL",
  "shop_location": "Ho Chi Minh",
  "rating_star": 4.5,
  "rating_count": [10, 5, 3, 2, 1]  // [5*, 4*, 3*, 2*, 1*]
}
```"""
    
    add_paragraph(document, content_2_2)
    
    # 2.3 Giới thiệu TikTok Shop
    add_heading(document, "2.3. Giới thiệu TikTok Shop", level=2)
    
    content_2_3 = """TikTok Shop là tính năng thương mại điện tử được tích hợp vào nền tảng TikTok, cho phép người dùng mua sắm trực tiếp từ các video và livestream. TikTok Shop tại Việt Nam được ra mắt vào năm 2022 và đã phát triển nhanh chóng nhờ sự phổ biến của nền tảng TikTok (hơn 20 triệu người dùng tại Việt Nam).

**2.3.1. Đặc điểm nổi bật**:

1. **Tích hợp với nội dung video**:
   - Sản phẩm được giới thiệu trực tiếp trong video
   - Người dùng có thể mua ngay mà không cần rời khỏi ứng dụng
   - Livestream bán hàng với tương tác cao

2. **Thuật toán gợi ý**:
   - Sử dụng thuật toán For You Page (FYP) của TikTok
   - Gợi ý sản phẩm dựa trên hành vi xem video
   - Personalization mạnh mẽ

3. **Cộng đồng và influencer**:
   - Nhiều KOLs và influencers bán hàng trên TikTok Shop
   - Tạo xu hướng và viral products
   - Tương tác cao giữa người bán và người mua

**2.3.2. API và tích hợp**:

TikTok Shop cung cấp TikTok Shop API cho phép:
- **Product Management**: Quản lý sản phẩm, inventory
- **Order Management**: Xử lý đơn hàng
- **Fulfillment**: Quản lý vận chuyển
- **Analytics**: Thống kê và báo cáo

**Authentication**: OAuth 2.0 với access token và refresh token"""
    
    add_paragraph(document, content_2_3)
    
    # 2.4 Các nghiên cứu liên quan
    add_heading(document, "2.4. Các nghiên cứu và ứng dụng liên quan", level=2)
    
    content_2_4 = """**2.4.1. Ứng dụng so sánh giá**

Các ứng dụng so sánh giá đã được phát triển từ lâu trên thế giới:

- **PriceSpider** (Mỹ): So sánh giá từ nhiều nhà bán lẻ, tích hợp với hơn 10,000 retailers
- **ShopSavvy** (Mỹ): Ứng dụng mobile scan barcode và so sánh giá
- **PriceRunner** (Châu Âu): So sánh giá cho thị trường châu Âu

Tuy nhiên, tại Việt Nam, các ứng dụng này chưa phổ biến và chưa có ứng dụng nào tích hợp đầy đủ các nền tảng thương mại điện tử Việt Nam.

**2.4.2. Hệ thống gợi ý sản phẩm**

Hệ thống gợi ý (Recommendation System) là một lĩnh vực nghiên cứu quan trọng:

**Collaborative Filtering**:
- **User-Based CF**: Tìm người dùng tương tự và gợi ý sản phẩm họ đã mua
- **Item-Based CF**: Tìm sản phẩm tương tự dựa trên hành vi người dùng
- **Matrix Factorization**: Sử dụng SVD, NMF để phân tích latent factors

**Content-Based Filtering**:
- Phân tích đặc điểm sản phẩm (category, price, brand)
- So sánh với sản phẩm người dùng đã thích/xem
- Sử dụng TF-IDF, word embeddings

**Hybrid Approach**:
- Kết hợp Collaborative và Content-Based
- Weighted combination hoặc switching
- Ensemble methods

**Deep Learning Approaches**:
- Neural Collaborative Filtering (He et al., 2017)
- Wide & Deep Learning (Cheng et al., 2016)
- DeepFM (Guo et al., 2017)

**2.4.3. Tích hợp đa nền tảng**

Nghiên cứu về tích hợp dữ liệu từ nhiều nguồn:

- **Data Integration**: Chuẩn hóa schema từ nhiều nguồn (Doan et al., 2012)
- **API Aggregation**: Tổng hợp API từ nhiều services (Richardson & Ruby, 2007)
- **Microservices Architecture**: Xây dựng hệ thống phân tán (Newman, 2015)"""
    
    add_paragraph(document, content_2_4)
    
    # 2.5 PhoBERT và NLP cho tiếng Việt
    add_heading(document, "2.5. PhoBERT và Xử lý Ngôn ngữ Tự nhiên cho Tiếng Việt", level=2)
    
    content_2_5 = """**2.5.1. Tổng quan về BERT và Pre-trained Language Models**

BERT (Bidirectional Encoder Representations from Transformers) được giới thiệu bởi Devlin et al. (2018) là một mô hình pre-trained language model dựa trên kiến trúc Transformer. BERT đã cách mạng hóa lĩnh vực NLP với khả năng hiểu ngữ nghĩa sâu của văn bản thông qua pre-training trên dữ liệu lớn.

**Kiến trúc BERT**:
- **Encoder-only architecture**: Chỉ sử dụng encoder của Transformer
- **Bidirectional context**: Đọc cả hai chiều (trái-phải và phải-trái)
- **Masked Language Modeling (MLM)**: Dự đoán từ bị mask
- **Next Sentence Prediction (NSP)**: Dự đoán câu tiếp theo

**2.5.2. PhoBERT: Pre-trained Language Model cho Tiếng Việt**

PhoBERT được phát triển bởi VinAI Research và công bố trong nghiên cứu "PhoBERT: Pre-trained language models for Vietnamese" (Nguyen & Nguyen, 2020). Đây là mô hình BERT đầu tiên được pre-train đặc biệt cho tiếng Việt.

**Pre-training Corpus**:
- **Kích thước**: 20GB văn bản tiếng Việt
- **Nguồn dữ liệu**:
  - Wikipedia tiếng Việt (1.2GB)
  - News articles từ các trang tin tức uy tín (VnExpress, Dân Trí, Tuổi Trẻ)
  - Legal documents
  - Literature và creative writing

**Tokenization**:
- Sử dụng WordPiece tokenization
- Vocabulary size: ~66,000 tokens
- Được tối ưu cho tiếng Việt, xử lý tốt:
  - Từ ghép (compound words): "máy tính", "điện thoại"
  - Từ láy (reduplicative words): "đẹp đẽ", "xinh xắn"
  - Dấu thanh: á, à, ả, ã, ạ

**Kiến trúc**:
- Base model: 12 layers, 768 hidden dimensions, 12 attention heads
- Parameters: ~135M
- Tương đương BERT-base

**Pre-training Objectives**:
1. **Masked Language Modeling (MLM)**:
   - 15% tokens được mask
   - 80% thay bằng [MASK]
   - 10% random token
   - 10% giữ nguyên

2. **Next Sentence Prediction (NSP)**:
   - Dự đoán câu tiếp theo có phải là câu thực sự tiếp theo không
   - (Lưu ý: Nghiên cứu sau này cho thấy NSP không cần thiết)

**2.5.3. Ứng dụng PhoBERT trong Sentiment Analysis**

PhoBERT đã được chứng minh hiệu quả trong nhiều tác vụ NLP tiếng Việt:

**Benchmark Results** (trên Vietnamese NLP tasks):
- **POS Tagging**: F1 = 96.9%
- **Named Entity Recognition**: F1 = 94.6%
- **Sentiment Analysis**: Accuracy = 91.2%
- **Question Answering**: F1 = 82.1%

**Fine-tuning cho Sentiment Analysis**:
1. Thêm classification head lên trên PhoBERT backbone
2. Fine-tune trên dataset sentiment tiếng Việt
3. Sử dụng learning rate nhỏ (2e-5 đến 5e-5)
4. Data augmentation với back-translation, synonym replacement

**So sánh với các mô hình khác**:
- **TF-IDF + SVM**: Accuracy ~75%
- **Word2Vec + LSTM**: Accuracy ~82%
- **mBERT (multilingual BERT)**: Accuracy ~85%
- **PhoBERT (fine-tuned)**: Accuracy ~91%

PhoBERT vượt trội nhờ được pre-train đặc biệt cho tiếng Việt, hiểu sâu ngữ nghĩa và context của tiếng Việt."""
    
    add_paragraph(document, content_2_5)
    
    # 2.6 Cơ sở khoa học và lý luận
    add_heading(document, "2.6. Cơ sở khoa học và lý luận", level=2)
    
    content_2_6 = """**2.6.1. Kiến trúc phần mềm**

Đề tài áp dụng các nguyên tắc kiến trúc phần mềm hiện đại:

**Layered Architecture (Kiến trúc phân tầng)**:
- **Presentation Layer**: Giao diện người dùng (React)
- **Application Layer**: Business logic và API (FastAPI)
- **Domain Layer**: Domain models và business rules
- **Infrastructure Layer**: Database, external services

**Separation of Concerns**: Mỗi layer chỉ quan tâm đến một khía cạnh cụ thể, giảm coupling và tăng cohesion.

**Dependency Inversion**: High-level modules không phụ thuộc vào low-level modules, cả hai phụ thuộc vào abstractions.

**2.6.2. Database Design Principles**

**Normalization**: 
- Đưa database về dạng chuẩn 3NF (Third Normal Form)
- Giảm redundancy và đảm bảo data integrity

**Indexing Strategy**:
- Primary indexes trên primary keys
- Secondary indexes trên foreign keys và columns thường query
- Composite indexes cho multi-column queries
- Partial indexes cho filtered queries

**ACID Properties**:
- **Atomicity**: Mỗi transaction là một đơn vị không thể chia nhỏ
- **Consistency**: Database luôn ở trạng thái nhất quán
- **Isolation**: Transactions không ảnh hưởng lẫn nhau
- **Durability**: Dữ liệu được lưu vĩnh viễn sau khi commit

**2.6.3. API Design Principles**

**RESTful API Design**:
- Resource-based URLs
- Sử dụng đúng HTTP methods (GET, POST, PUT, DELETE)
- Stateless: Mỗi request chứa đầy đủ thông tin cần thiết
- Cacheable responses

**API Versioning**:
- URL versioning: `/api/v1/products`
- Header versioning: `Accept: application/vnd.api+json;version=1`

**Error Handling**:
- Consistent error response format
- Appropriate HTTP status codes
- Detailed error messages cho development, generic messages cho production

**2.6.4. Frontend Architecture**

**Component-Based Architecture**:
- Tách UI thành các components nhỏ, reusable
- Single Responsibility Principle: Mỗi component có một nhiệm vụ cụ thể

**State Management**:
- Local state với useState cho state cục bộ
- Global state với Context API hoặc Redux
- Server state với React Query

**Performance Optimization**:
- Code splitting và lazy loading
- Memoization với useMemo và useCallback
- Virtual scrolling cho long lists
- Image optimization và lazy loading"""
    
    add_paragraph(document, content_2_6)
    
    add_page_break(document)

