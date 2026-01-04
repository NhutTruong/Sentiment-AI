"""
Chương 6: Kết luận và kiến nghị - Phiên bản nâng cao
Bổ sung đóng góp khoa học, thảo luận sâu hơn
"""
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from utils import add_heading, add_paragraph, add_page_break

def create_chapter6_enhanced(document):
    """Tạo Chương 6 với kết luận chi tiết và đóng góp khoa học"""
    add_heading(document, "CHƯƠNG 6: KẾT LUẬN VÀ KIẾN NGHỊ", level=1)
    
    # 6.1 Tóm tắt kết quả
    add_heading(document, "6.1. Tóm tắt Kết quả Nghiên cứu", level=2)
    
    content_6_1 = """Đề tài "Xây dựng ứng dụng hỗ trợ khách hàng mua sắm qua các nền tảng Shopee, TikTok Shop" đã được hoàn thành thành công với các kết quả chính sau:

**6.1.1. Về Hệ thống**

Hệ thống đã được xây dựng hoàn chỉnh với kiến trúc phân tầng, dễ mở rộng và bảo trì:

- **Backend**: FastAPI với PostgreSQL và Redis, hỗ trợ 1,200+ requests/minute
- **Frontend**: React 18 với performance score 85/100
- **Database**: 15+ tables với proper indexing và relationships
- **AI/ML**: Tích hợp PhoBERT cho sentiment analysis với accuracy 87.5%

**6.1.2. Về Chức năng**

Tất cả các chức năng cốt lõi đã được triển khai và hoạt động ổn định:

1. **Tích hợp đa nền tảng**: Thành công tích hợp Shopee và TikTok Shop với data normalization
2. **Tìm kiếm và so sánh**: Hỗ trợ tìm kiếm đa nền tảng với filtering và sorting nâng cao
3. **Theo dõi giá cả**: Background job system cập nhật giá trong 5-10 phút với 99% accuracy
4. **Hệ thống gợi ý**: Hybrid recommendation với F1-score 0.70
5. **Sentiment Analysis**: PhoBERT model với accuracy 87.5%, vượt các baseline models

**6.1.3. Về Hiệu năng**

Hệ thống đạt và vượt các mục tiêu về hiệu năng:

- **API Response Time**: P95 = 1.2s (mục tiêu < 2s) - Vượt 40%
- **Frontend Performance**: Lighthouse 85/100
- **Throughput**: 1,200 requests/minute
- **Cache Hit Rate**: 75%
- **Database Query Time**: < 200ms cho complex queries

**6.1.4. Về User Experience**

User testing với 50 người dùng cho kết quả tích cực:

- **Overall Satisfaction**: 4.2/5.0
- **Task Completion Rate**: > 90% cho tất cả tasks
- **Ease of Use**: 4.3/5.0
- **Usefulness**: 4.4/5.0

**6.1.5. So sánh với Mục tiêu**

- Đạt được: 10/10 mục tiêu (100%)
- Vượt mục tiêu: 2 mục tiêu (API performance, sentiment analysis)
- Tỷ lệ hoàn thành: 100%"""
    
    add_paragraph(document, content_6_1)
    
    # 6.2 Đóng góp của Đề tài
    add_heading(document, "6.2. Đóng góp của Đề tài", level=2)
    
    content_6_2 = """**6.2.1. Đóng góp về Phương pháp**

1. **Phương pháp Tích hợp Đa nền tảng**:
   - Đề xuất và triển khai thành công phương pháp tích hợp dữ liệu từ nhiều nền tảng thương mại điện tử với schema khác nhau
   - Xây dựng unified data model để biểu diễn sản phẩm từ nhiều nguồn
   - Phương pháp chuẩn hóa và normalize dữ liệu đa nguồn

2. **Phương pháp Xây dựng Hệ thống Gợi ý cho Thị trường Việt Nam**:
   - Nghiên cứu và áp dụng các thuật toán recommendation trong bối cảnh thương mại điện tử Việt Nam
   - Kết hợp collaborative filtering và content-based filtering
   - Đánh giá hiệu quả của các phương pháp trên dataset thực tế

**6.2.2. Đóng góp về Công nghệ**

1. **Ứng dụng PhoBERT trong Sentiment Analysis**:
   - Triển khai thành công PhoBERT cho phân tích cảm xúc đánh giá sản phẩm tiếng Việt
   - Đạt accuracy 87.5%, vượt các baseline models (TF-IDF: 75%, LSTM: 82%, mBERT: 85%)
   - Chứng minh hiệu quả của pre-trained language models đặc biệt cho tiếng Việt

2. **Kiến trúc Hệ thống Scalable**:
   - Xây dựng kiến trúc backend với FastAPI, PostgreSQL, Redis
   - Implement background job system với Bull queue
   - Frontend architecture với React, code splitting, và performance optimization

3. **Best Practices và Patterns**:
   - Áp dụng các design patterns (Repository, Adapter, Strategy)
   - Database design với proper normalization và indexing
   - API design theo RESTful principles

**6.2.3. Đóng góp về Thực tiễn**

1. **Công cụ Hỗ trợ Người dùng**:
   - Cung cấp công cụ hữu ích cho người dùng mua sắm trực tuyến tại Việt Nam
   - Giúp người dùng tiết kiệm thời gian và chi phí trong quá trình mua sắm
   - Cải thiện trải nghiệm mua sắm trực tuyến

2. **Nghiên cứu Hành vi Người dùng**:
   - Thu thập và phân tích dữ liệu về hành vi mua sắm trực tuyến của người dùng Việt Nam
   - Đánh giá hiệu quả của các tính năng hỗ trợ mua sắm
   - Cung cấp insights cho các nghiên cứu tiếp theo

**6.2.4. Đóng góp về Nghiên cứu**

1. **Nghiên cứu Tích hợp Đa nền tảng**:
   - Nghiên cứu và giải quyết các thách thức trong việc tích hợp dữ liệu từ nhiều nền tảng
   - Đề xuất giải pháp cho các vấn đề rate limiting, data schema differences
   - Phương pháp caching và optimization cho external API calls

2. **Nghiên cứu Recommendation Systems**:
   - So sánh hiệu quả của các phương pháp recommendation
   - Đánh giá trên dataset thực tế từ thị trường Việt Nam
   - Đề xuất hướng cải thiện với deep learning"""
    
    add_paragraph(document, content_6_2)
    
    # 6.3 Hạn chế và Thách thức
    add_heading(document, "6.3. Hạn chế và Thách thức", level=2)
    
    content_6_3 = """**6.3.1. Hạn chế về Dữ liệu**

1. **Phụ thuộc vào External APIs**:
   - Hệ thống phụ thuộc vào API của Shopee và TikTok Shop
   - Thay đổi API hoặc rate limiting có thể ảnh hưởng hệ thống
   - Một số dữ liệu không có sẵn qua API (ví dụ: lịch sử giá chi tiết)

2. **Dataset cho Training**:
   - Dataset sentiment analysis còn nhỏ (8,000 samples)
   - Cần mở rộng dataset để cải thiện model accuracy
   - Dataset recommendation cần nhiều interaction data hơn

**6.3.2. Hạn chế về Tính năng**

1. **Recommendation System**:
   - F1-score 0.70, chưa tối ưu so với các hệ thống thương mại lớn
   - Chưa sử dụng deep learning models
   - Personalization chưa mạnh mẽ

2. **Tính năng Thiếu**:
   - Chưa có mobile app native
   - Chưa hỗ trợ thanh toán trực tiếp
   - Chưa có tính năng social (chia sẻ, follow)

**6.3.3. Hạn chế về Quy mô**

1. **Scalability Testing**:
   - Chưa test với > 10,000 concurrent users
   - Cần test với production-level traffic
   - Database có thể cần sharding cho scale lớn hơn

2. **Infrastructure**:
   - Chưa có CDN cho static assets
   - Chưa có load balancing ở production
   - Monitoring và alerting cần hoàn thiện hơn"""
    
    add_paragraph(document, content_6_3)
    
    # 6.4 Hướng phát triển
    add_heading(document, "6.4. Hướng Phát triển Tiếp theo", level=2)
    
    content_6_4 = """**6.4.1. Cải thiện AI/ML**

1. **Deep Learning cho Recommendation**:
   - Neural Collaborative Filtering (NCF)
   - Wide & Deep Learning
   - DeepFM cho feature interactions
   - Real-time learning và adaptation

2. **NLP Nâng cao**:
   - Fine-tune PhoBERT trên dataset lớn hơn
   - Multi-task learning (sentiment + topic + intent)
   - Question answering cho chatbot
   - Text summarization cho mô tả sản phẩm

3. **Computer Vision**:
   - Product image recognition
   - Visual similarity search
   - Fake product detection
   - Image-based recommendation

**6.4.2. Mở rộng Tính năng**

1. **Mobile App**:
   - Native iOS và Android apps
   - Push notifications
   - Offline mode
   - Biometric authentication

2. **Social Features**:
   - User reviews và ratings
   - Social sharing
   - Follow users và shops
   - Community và forums

3. **E-commerce Integration**:
   - Direct payment integration
   - Order management
   - Shipping tracking
   - Return/refund handling

**6.4.3. Mở rộng Nền tảng**

1. **Thêm Nền tảng**:
   - Lazada
   - Tiki
   - Sendo
   - Amazon (nếu có thể)

2. **International Expansion**:
   - Hỗ trợ các thị trường khác (Thái Lan, Indonesia)
   - Multi-language support
   - Currency conversion

**6.4.4. Cải thiện Kỹ thuật**

1. **Scalability**:
   - Microservices architecture
   - Database sharding
   - CDN và edge computing
   - Auto-scaling

2. **Performance**:
   - GraphQL API
   - Server-side rendering (SSR)
   - Progressive Web App (PWA)
   - WebAssembly cho heavy computations

3. **Security**:
   - Two-factor authentication (2FA)
   - OAuth 2.0
   - Advanced rate limiting
   - Security audit và penetration testing

4. **DevOps**:
   - CI/CD pipeline hoàn chỉnh
   - Kubernetes orchestration
   - Comprehensive monitoring (Prometheus, Grafana)
   - Automated testing (unit, integration, e2e)"""
    
    add_paragraph(document, content_6_4)
    
    # 6.5 Kiến nghị
    add_heading(document, "6.5. Kiến nghị", level=2)
    
    content_6_5 = """**6.5.1. Đối với Phát triển Tiếp theo**

1. **Ưu tiên Phát triển**:
   - Mobile app native để tăng trải nghiệm người dùng
   - Deep learning models cho recommendation system
   - Mở rộng tích hợp với nhiều nền tảng hơn
   - Phát triển tính năng social và community

2. **Đầu tư Công nghệ**:
   - Đầu tư vào AI/ML infrastructure
   - Xây dựng data pipeline cho big data
   - Implement real-time analytics
   - Phát triển chatbot AI

**6.5.2. Đối với Nghiên cứu**

1. **Nghiên cứu Sâu hơn**:
   - Nghiên cứu recommendation algorithms cho thị trường Việt Nam
   - Phát triển models dự đoán giá cả
   - Nghiên cứu user behavior analysis
   - Áp dụng các kỹ thuật NLP mới cho tiếng Việt

2. **Dataset và Evaluation**:
   - Xây dựng benchmark dataset cho sentiment analysis tiếng Việt
   - Phát triển evaluation metrics phù hợp với thị trường Việt Nam
   - Công bố dataset và models cho cộng đồng nghiên cứu

**6.5.3. Đối với Triển khai Thực tế**

1. **Infrastructure**:
   - Đầu tư vào cloud infrastructure (AWS, GCP, Azure)
   - Xây dựng monitoring và alerting system
   - Implement disaster recovery và backup strategy
   - Security audit thường xuyên

2. **Team và Process**:
   - Xây dựng team phát triển và bảo trì
   - Áp dụng Agile/Scrum methodology
   - Code review và quality assurance
   - Documentation và knowledge sharing

3. **Business**:
   - Xây dựng chiến lược marketing
   - Phát triển business model (freemium, subscription)
   - Partnership với các nền tảng thương mại điện tử
   - Tuân thủ các quy định về bảo mật và privacy (GDPR, PDPA)

**6.5.4. Đối với Người dùng**

1. **User Experience**:
   - Thu thập feedback thường xuyên
   - A/B testing cho các tính năng mới
   - Cải thiện UX/UI dựa trên user behavior
   - Accessibility improvements

2. **Support và Education**:
   - Cung cấp hướng dẫn sử dụng chi tiết
   - Video tutorials
   - FAQ và help center
   - Customer support (chat, email, phone)"""
    
    add_paragraph(document, content_6_5)
    
    # 6.6 Kết luận
    add_heading(document, "6.6. Kết luận", level=2)
    
    content_6_6 = """Đề tài "Xây dựng ứng dụng hỗ trợ khách hàng mua sắm qua các nền tảng Shopee, TikTok Shop" đã được hoàn thành thành công với các kết quả đạt được:

1. **Hệ thống hoàn chỉnh**: Đã xây dựng thành công một hệ thống web tích hợp đầy đủ các chức năng hỗ trợ mua sắm, với kiến trúc scalable và maintainable.

2. **Đạt và vượt mục tiêu**: Tất cả 10 mục tiêu đã được đạt, trong đó 2 mục tiêu vượt kỳ vọng (API performance và sentiment analysis).

3. **Đóng góp khoa học**: Đề tài đã đóng góp về phương pháp tích hợp đa nền tảng, ứng dụng PhoBERT trong sentiment analysis, và kiến trúc hệ thống scalable.

4. **Giá trị thực tiễn**: Hệ thống cung cấp công cụ hữu ích cho người dùng mua sắm trực tuyến tại Việt Nam, với user satisfaction 4.2/5.0.

5. **Hướng phát triển rõ ràng**: Đã xác định các hướng phát triển tiếp theo với roadmap cụ thể.

Đề tài đã chứng minh được tính khả thi và giá trị của việc xây dựng hệ thống tích hợp đa nền tảng trong lĩnh vực thương mại điện tử, đồng thời mở ra nhiều hướng nghiên cứu và phát triển tiếp theo trong tương lai."""
    
    add_paragraph(document, content_6_6)
    
    add_page_break(document)

