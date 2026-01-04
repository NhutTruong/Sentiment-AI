"""
Chương 6: Kết luận và kiến nghị
"""
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from utils import add_heading, add_paragraph, add_page_break

def create_chapter6(document):
    """Tạo Chương 6: Kết luận và kiến nghị"""
    add_heading(document, "CHƯƠNG 6: KẾT LUẬN VÀ KIẾN NGHỊ", level=1)
    
    # 6.1 Tóm tắt kết quả
    add_heading(document, "6.1. Tóm tắt kết quả", level=2)
    
    content_6_1 = """Đề tài "Xây dựng ứng dụng hỗ trợ khách hàng mua sắm qua các nền tảng Shopee, TikTok Shop" đã được hoàn thành với các kết quả chính sau:

**1. Hệ thống đã được xây dựng thành công:**
- Ứng dụng web hoàn chỉnh với đầy đủ các chức năng cơ bản
- Tích hợp thành công với hai nền tảng thương mại điện tử lớn
- Giao diện người dùng thân thiện, responsive
- Hiệu năng tốt, đáp ứng các yêu cầu đặt ra

**2. Các chức năng chính:**
- Tìm kiếm và so sánh sản phẩm giữa các nền tảng
- Theo dõi giá cả tự động với thông báo
- Hệ thống gợi ý sản phẩm thông minh
- Quản lý danh sách yêu thích và lịch sử

**3. Công nghệ và kỹ thuật:**
- Sử dụng các công nghệ web hiện đại (React, Node.js)
- Kiến trúc hệ thống linh hoạt, dễ mở rộng
- Áp dụng các best practices trong phát triển phần mềm

**4. Đánh giá:**
- Đạt được tất cả các mục tiêu đề ra
- Hiệu năng vượt mục tiêu ban đầu
- Độ chính xác dữ liệu cao (> 97%)
- Phản hồi tích cực từ người dùng thử nghiệm

Đề tài đã chứng minh được tính khả thi và giá trị thực tiễn của việc xây dựng ứng dụng tích hợp đa nền tảng trong lĩnh vực thương mại điện tử."""
    add_paragraph(document, content_6_1)
    
    # 6.2 Hướng phát triển tiếp theo
    add_heading(document, "6.2. Hướng phát triển tiếp theo", level=2)
    
    add_heading(document, "6.2.1. Ứng dụng AI và Machine Learning", level=3)
    content_6_2_1 = """**Deep Learning cho Recommendation System:**
- Sử dụng Neural Collaborative Filtering
- Deep learning models cho content-based filtering
- Hybrid models kết hợp nhiều kỹ thuật
- Real-time learning và adaptation

**Natural Language Processing:**
- Phân tích đánh giá sản phẩm bằng NLP
- Sentiment analysis cho reviews
- Tự động tóm tắt mô tả sản phẩm
- Chatbot hỗ trợ người dùng bằng tiếng Việt

**Computer Vision:**
- Nhận dạng sản phẩm từ hình ảnh
- So sánh sản phẩm dựa trên hình ảnh
- Phát hiện sản phẩm giả, hàng nhái

**Predictive Analytics:**
- Dự đoán xu hướng giá cả
- Dự đoán nhu cầu sản phẩm
- Phân tích xu hướng thị trường"""
    add_paragraph(document, content_6_2_1)
    
    add_heading(document, "6.2.2. Big Data và Analytics", level=3)
    content_6_2_2 = """**Xử lý dữ liệu lớn:**
- Sử dụng Apache Spark cho xử lý dữ liệu
- Data warehouse cho phân tích
- Real-time data processing với Kafka
- Data lake cho lưu trữ dữ liệu thô

**Business Intelligence:**
- Dashboard phân tích xu hướng
- Báo cáo tự động
- Phân tích hành vi người dùng chi tiết
- A/B testing cho các tính năng mới

**Data Mining:**
- Phát hiện patterns trong dữ liệu
- Phân cụm người dùng và sản phẩm
- Phát hiện anomalies (giá bất thường, sản phẩm giả)"""
    add_paragraph(document, content_6_2_2)
    
    add_heading(document, "6.2.3. Mở rộng đa nền tảng", level=3)
    content_6_2_3 = """**Thêm các nền tảng mới:**
- Lazada
- Tiki
- Sendo
- Amazon (nếu có thể)
- Các nền tảng quốc tế khác

**Tích hợp thanh toán:**
- Tích hợp ví điện tử (MoMo, ZaloPay, VNPay)
- Hỗ trợ thanh toán trực tiếp trong ứng dụng
- Quản lý đơn hàng

**Tích hợp vận chuyển:**
- So sánh phí vận chuyển
- Theo dõi đơn hàng
- Tích hợp với các đơn vị vận chuyển"""
    add_paragraph(document, content_6_2_3)
    
    add_heading(document, "6.2.4. Tính năng nâng cao", level=3)
    content_6_2_4 = """**Social Features:**
- Chia sẻ danh sách yêu thích
- Đánh giá và review sản phẩm
- Follow người dùng khác
- Community và forum

**Gamification:**
- Điểm thưởng cho hoạt động
- Badges và achievements
- Leaderboard
- Referral program

**Personalization:**
- Personalized dashboard
- Customizable preferences
- Smart notifications
- Learning từ hành vi người dùng

**Mobile App:**
- Native iOS app
- Native Android app
- Push notifications
- Offline mode"""
    add_paragraph(document, content_6_2_4)
    
    add_heading(document, "6.2.5. Cải thiện kỹ thuật", level=3)
    content_6_2_5 = """**Scalability:**
- Microservices architecture
- Load balancing
- Auto-scaling
- CDN cho static assets

**Performance:**
- GraphQL API
- Server-side rendering (SSR)
- Progressive Web App (PWA)
- Edge computing

**Security:**
- Two-factor authentication (2FA)
- OAuth 2.0
- Rate limiting nâng cao
- Security audit thường xuyên

**DevOps:**
- CI/CD pipeline hoàn chỉnh
- Container orchestration (Kubernetes)
- Monitoring và alerting
- Automated testing"""
    add_paragraph(document, content_6_2_5)
    
    # 6.3 Kiến nghị
    add_heading(document, "6.3. Kiến nghị", level=2)
    
    content_6_3 = """**1. Đối với phát triển tiếp theo:**
- Ưu tiên phát triển mobile app để tăng trải nghiệm người dùng
- Đầu tư vào AI/ML để cải thiện hệ thống gợi ý
- Mở rộng tích hợp với nhiều nền tảng hơn
- Phát triển tính năng social và community

**2. Đối với nghiên cứu:**
- Nghiên cứu sâu hơn về recommendation algorithms
- Phát triển models dự đoán giá cả
- Nghiên cứu về user behavior analysis
- Áp dụng các kỹ thuật NLP cho tiếng Việt

**3. Đối với triển khai thực tế:**
- Cần có team phát triển và bảo trì
- Đầu tư vào infrastructure và hosting
- Xây dựng chiến lược marketing
- Tuân thủ các quy định về bảo mật và privacy

**4. Đối với người dùng:**
- Thu thập feedback thường xuyên
- Cải thiện UX/UI dựa trên phản hồi
- Cung cấp hướng dẫn sử dụng
- Hỗ trợ khách hàng tốt"""
    add_paragraph(document, content_6_3)
    
    add_page_break(document)

