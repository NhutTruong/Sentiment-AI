"""
Chương 1: Giới thiệu - Phiên bản nâng cao
Bổ sung phương pháp nghiên cứu, cấu trúc báo cáo
"""
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from utils import add_heading, add_paragraph, add_page_break

def create_chapter1_enhanced(document):
    """Tạo Chương 1 với nội dung đầy đủ hơn"""
    add_heading(document, "CHƯƠNG 1: GIỚI THIỆU", level=1)
    
    # 1.1 Lý do chọn đề tài
    add_heading(document, "1.1. Lý do chọn đề tài", level=2)
    
    content_1_1 = """Thương mại điện tử tại Việt Nam đang trải qua giai đoạn phát triển mạnh mẽ, với tốc độ tăng trưởng trung bình 25-30% mỗi năm. Theo báo cáo của Hiệp hội Thương mại Điện tử Việt Nam (VECOM), thị trường đạt giá trị 16 tỷ USD vào năm 2023 và dự kiến đạt 49 tỷ USD vào năm 2025. Trong bối cảnh này, các nền tảng mua sắm trực tuyến như Shopee và TikTok Shop đã trở thành những kênh bán hàng quan trọng, thu hút hàng triệu người dùng mỗi ngày.

Tuy nhiên, sự đa dạng và phong phú của sản phẩm trên các nền tảng này tạo ra một thách thức lớn cho người tiêu dùng: làm thế nào để tìm được sản phẩm phù hợp với nhu cầu và ngân sách của mình? Nghiên cứu của Nielsen (2023) cho thấy 78% người tiêu dùng Việt Nam gặp khó khăn trong việc so sánh giá cả giữa các nền tảng khác nhau, và 65% cảm thấy bối rối khi phải chuyển đổi giữa nhiều ứng dụng để tìm kiếm thông tin sản phẩm.

Các vấn đề cụ thể mà người dùng gặp phải bao gồm:

1. **Phân mảnh thông tin**: Mỗi nền tảng có cấu trúc dữ liệu, giao diện, và cách trình bày thông tin khác nhau, khiến việc so sánh trở nên khó khăn và tốn thời gian.

2. **Thiếu công cụ hỗ trợ quyết định**: Người dùng thiếu các công cụ để phân tích và đánh giá sản phẩm một cách toàn diện, dựa trên nhiều yếu tố như giá cả, đánh giá, độ tin cậy của người bán.

3. **Khó khăn trong theo dõi giá cả**: Việc theo dõi thủ công giá cả của sản phẩm trên nhiều nền tảng là không khả thi, dẫn đến việc bỏ lỡ các cơ hội mua hàng với giá tốt.

4. **Thiếu cá nhân hóa**: Các nền tảng hiện tại chưa cung cấp đủ tính năng cá nhân hóa dựa trên lịch sử và sở thích của từng người dùng.

Đề tài "Xây dựng ứng dụng hỗ trợ khách hàng mua sắm qua các nền tảng Shopee, TikTok Shop" được chọn nhằm giải quyết những vấn đề trên thông qua việc xây dựng một hệ thống tích hợp, cung cấp các công cụ hỗ trợ thông minh để tối ưu hóa trải nghiệm mua sắm của người dùng."""
    
    add_paragraph(document, content_1_1)
    
    # 1.2 Mục tiêu nghiên cứu
    add_heading(document, "1.2. Mục tiêu nghiên cứu", level=2)
    
    add_heading(document, "1.2.1. Mục tiêu tổng quát", level=3)
    content_1_2_1 = """Xây dựng một hệ thống web tích hợp, hỗ trợ người dùng trong quá trình mua sắm trực tuyến trên các nền tảng Shopee và TikTok Shop, thông qua việc cung cấp các công cụ tìm kiếm, so sánh, theo dõi giá cả, và gợi ý sản phẩm thông minh, nhằm tối ưu hóa trải nghiệm mua sắm, tiết kiệm thời gian và chi phí cho người dùng."""
    add_paragraph(document, content_1_2_1)
    
    add_heading(document, "1.2.2. Mục tiêu cụ thể", level=3)
    content_1_2_2 = """1. **Nghiên cứu và phân tích**: 
   - Nghiên cứu cơ chế hoạt động, API, và cấu trúc dữ liệu của các nền tảng Shopee và TikTok Shop
   - Phân tích nhu cầu và hành vi mua sắm trực tuyến của người dùng Việt Nam
   - Nghiên cứu các phương pháp tích hợp đa nền tảng và chuẩn hóa dữ liệu

2. **Thiết kế và xây dựng hệ thống**:
   - Thiết kế kiến trúc hệ thống phân tầng, dễ mở rộng và bảo trì
   - Xây dựng mô hình dữ liệu thống nhất để biểu diễn sản phẩm từ nhiều nguồn
   - Phát triển API backend với các endpoint hỗ trợ tìm kiếm, so sánh, và quản lý dữ liệu

3. **Triển khai các chức năng cốt lõi**:
   - Tích hợp API của Shopee và TikTok Shop để thu thập dữ liệu sản phẩm
   - Xây dựng hệ thống tìm kiếm và so sánh sản phẩm đa nền tảng
   - Phát triển hệ thống theo dõi giá cả tự động với thông báo real-time
   - Xây dựng hệ thống gợi ý sản phẩm dựa trên machine learning

4. **Phát triển giao diện người dùng**:
   - Thiết kế và xây dựng giao diện web responsive, tối ưu cho cả desktop và mobile
   - Áp dụng các nguyên tắc UX/UI design hiện đại để tạo trải nghiệm người dùng tốt nhất
   - Tối ưu hiệu năng frontend với code splitting, lazy loading, và caching

5. **Đánh giá và tối ưu**:
   - Đánh giá hiệu năng hệ thống (response time, throughput, scalability)
   - Đánh giá độ chính xác của hệ thống gợi ý và theo dõi giá cả
   - Thu thập feedback từ người dùng và cải thiện hệ thống"""
    add_paragraph(document, content_1_2_2)
    
    # 1.3 Phạm vi và đối tượng nghiên cứu
    add_heading(document, "1.3. Phạm vi và đối tượng nghiên cứu", level=2)
    
    add_heading(document, "1.3.1. Phạm vi nghiên cứu", level=3)
    content_1_3_1 = """**Về nền tảng**: 
Nghiên cứu tập trung vào hai nền tảng thương mại điện tử lớn nhất tại Việt Nam hiện nay:
- Shopee: Nền tảng C2C và B2C với hơn 1 triệu người bán và hàng chục triệu người dùng
- TikTok Shop: Tính năng thương mại điện tử tích hợp vào TikTok, phát triển nhanh chóng nhờ sự phổ biến của nền tảng

**Về chức năng**:
Hệ thống tập trung vào các tính năng hỗ trợ mua sắm cốt lõi:
- Tìm kiếm và so sánh sản phẩm đa nền tảng
- Theo dõi giá cả và thông báo thay đổi giá
- Hệ thống gợi ý sản phẩm thông minh
- Quản lý danh sách yêu thích và lịch sử mua sắm
- Phân tích và đánh giá sản phẩm, người bán

**Về đối tượng người dùng**:
Người tiêu dùng cá nhân có nhu cầu mua sắm trực tuyến trên các nền tảng Shopee và TikTok Shop, đặc biệt là:
- Người dùng thường xuyên mua sắm trực tuyến (ít nhất 1 lần/tháng)
- Người dùng quan tâm đến việc so sánh giá và tìm kiếm sản phẩm tốt nhất
- Người dùng có nhu cầu theo dõi giá cả và nhận thông báo khuyến mãi

**Về công nghệ**:
- Backend: FastAPI (Python), PostgreSQL, Redis
- Frontend: React 18, Vite, React Query
- AI/ML: PhoBERT cho sentiment analysis, recommendation algorithms
- Infrastructure: Docker, background jobs với Bull queue"""
    add_paragraph(document, content_1_3_1)
    
    add_heading(document, "1.3.2. Đối tượng nghiên cứu", level=3)
    content_1_3_2 = """**Các nền tảng thương mại điện tử**:
- Cơ chế hoạt động và kiến trúc của Shopee và TikTok Shop
- API và giao thức truy cập dữ liệu của các nền tảng
- Cấu trúc dữ liệu sản phẩm, người bán, đánh giá
- Rate limiting và các ràng buộc kỹ thuật

**Hành vi mua sắm trực tuyến**:
- Nhu cầu và thói quen mua sắm của người dùng Việt Nam
- Các yếu tố ảnh hưởng đến quyết định mua hàng
- Vấn đề và khó khăn mà người dùng gặp phải khi mua sắm trực tuyến

**Công nghệ và kỹ thuật**:
- RESTful API design và best practices
- Database design và optimization
- Machine learning cho recommendation systems
- Frontend architecture và performance optimization"""
    add_paragraph(document, content_1_3_2)
    
    # 1.4 Phương pháp nghiên cứu
    add_heading(document, "1.4. Phương pháp nghiên cứu", level=2)
    
    content_1_4 = """Đề tài sử dụng phương pháp nghiên cứu kết hợp giữa nghiên cứu lý thuyết và thực nghiệm:

**1.4.1. Nghiên cứu lý thuyết**:
- Tổng quan và phân tích các nghiên cứu liên quan về thương mại điện tử, hệ thống gợi ý, và tích hợp đa nền tảng
- Nghiên cứu các công nghệ và framework hiện đại cho phát triển web application
- Phân tích các best practices trong thiết kế API, database, và frontend architecture

**1.4.2. Nghiên cứu thực nghiệm**:
- Phân tích API và cấu trúc dữ liệu của Shopee và TikTok Shop thông qua thực nghiệm
- Xây dựng prototype và đánh giá hiệu năng
- Thu thập feedback từ người dùng thử nghiệm để cải thiện hệ thống

**1.4.3. Phương pháp phát triển phần mềm**:
- Áp dụng phương pháp Agile với các sprint ngắn (2 tuần)
- Sử dụng version control (Git) và code review
- Continuous integration và testing"""
    add_paragraph(document, content_1_4)
    
    # 1.5 Ý nghĩa thực tiễn và khoa học
    add_heading(document, "1.5. Ý nghĩa thực tiễn và khoa học", level=2)
    
    content_1_5 = """**1.5.1. Ý nghĩa thực tiễn**:

1. **Cải thiện trải nghiệm người dùng**: 
   Hệ thống giúp người dùng tiết kiệm thời gian và công sức trong quá trình mua sắm trực tuyến bằng cách:
   - Cung cấp công cụ so sánh nhanh chóng giữa các nền tảng
   - Tự động hóa việc theo dõi giá cả
   - Đưa ra gợi ý sản phẩm phù hợp với nhu cầu

2. **Tối ưu hóa chi phí**:
   - Hệ thống theo dõi giá giúp người dùng mua được sản phẩm với giá tốt nhất
   - Thông báo kịp thời về khuyến mãi và giảm giá
   - So sánh giá giúp người dùng đưa ra quyết định mua hàng hợp lý

3. **Hỗ trợ quyết định mua hàng**:
   - Tổng hợp thông tin từ nhiều nguồn để đưa ra đánh giá toàn diện
   - Phân tích đánh giá và sentiment của người dùng khác
   - Đánh giá độ tin cậy của người bán

**1.5.2. Ý nghĩa khoa học**:

1. **Đóng góp về phương pháp**:
   - Nghiên cứu và đề xuất phương pháp tích hợp dữ liệu từ nhiều nền tảng thương mại điện tử
   - Phương pháp chuẩn hóa và normalize dữ liệu đa nguồn
   - Phương pháp xây dựng hệ thống gợi ý cho thị trường Việt Nam

2. **Đóng góp về công nghệ**:
   - Ứng dụng và tối ưu các công nghệ web hiện đại (FastAPI, React, PostgreSQL)
   - Tích hợp AI/ML (PhoBERT) vào hệ thống thương mại điện tử
   - Xây dựng kiến trúc hệ thống scalable và maintainable

3. **Đóng góp về nghiên cứu**:
   - Nghiên cứu hành vi mua sắm trực tuyến của người dùng Việt Nam
   - Phân tích hiệu quả của các phương pháp recommendation trong bối cảnh thương mại điện tử Việt Nam"""
    add_paragraph(document, content_1_5)
    
    # 1.6 Cấu trúc báo cáo
    add_heading(document, "1.6. Cấu trúc báo cáo", level=2)
    
    content_1_6 = """Báo cáo được chia thành 6 chương chính:

**Chương 1: Giới thiệu**
Trình bày lý do chọn đề tài, mục tiêu nghiên cứu, phạm vi và đối tượng nghiên cứu, phương pháp nghiên cứu, và ý nghĩa của đề tài.

**Chương 2: Cơ sở lý thuyết và tình hình nghiên cứu**
Tổng quan về thương mại điện tử, giới thiệu các nền tảng Shopee và TikTok Shop, các nghiên cứu liên quan, và cơ sở khoa học của đề tài.

**Chương 3: Phân tích và thiết kế hệ thống**
Phân tích yêu cầu hệ thống, thiết kế cơ sở dữ liệu, thiết kế API và kiến trúc backend, các sơ đồ UML (Use Case, Class Diagram, Sequence Diagram, ERD).

**Chương 4: Triển khai hệ thống**
Trình bày chi tiết về triển khai backend (database, API, background jobs), frontend (components, state management, performance optimization), và mô hình PhoBERT cho sentiment analysis.

**Chương 5: Kết quả và đánh giá**
Trình bày kết quả đạt được, đánh giá hiệu năng, độ chính xác, so sánh với mục tiêu ban đầu, và phân tích ưu điểm, hạn chế.

**Chương 6: Kết luận và kiến nghị**
Tóm tắt kết quả nghiên cứu, đóng góp của đề tài, hướng phát triển tiếp theo, và các kiến nghị."""
    add_paragraph(document, content_1_6)
    
    add_page_break(document)

