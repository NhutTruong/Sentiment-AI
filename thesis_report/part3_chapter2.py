"""
Chương 2: Cơ sở lý thuyết và tình hình nghiên cứu
"""
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from .utils import add_heading, add_paragraph, add_page_break

def create_chapter2(document):
    """Tạo Chương 2: Cơ sở lý thuyết và tình hình nghiên cứu"""
    add_heading(document, "CHƯƠNG 2: CƠ SỞ LÝ THUYẾT VÀ TÌNH HÌNH NGHIÊN CỨU", level=1)
    
    # 2.1 Tổng quan về thương mại điện tử
    add_heading(document, "2.1. Tổng quan về thương mại điện tử", level=2)
    
    content_2_1 = """Thương mại điện tử (E-commerce) là việc mua bán hàng hóa và dịch vụ thông qua Internet và các mạng máy tính. Theo định nghĩa của Tổ chức Thương mại Thế giới (WTO), thương mại điện tử bao gồm việc sản xuất, quảng cáo, bán hàng và phân phối sản phẩm được thực hiện thông qua mạng Internet.

Thương mại điện tử đã trở thành một phần không thể thiếu trong nền kinh tế số hiện đại, đặc biệt là tại Việt Nam với tốc độ tăng trưởng nhanh chóng. Theo báo cáo của Hiệp hội Thương mại Điện tử Việt Nam (VECOM), thị trường thương mại điện tử Việt Nam đạt giá trị 16 tỷ USD vào năm 2023 và dự kiến sẽ tiếp tục tăng trưởng mạnh trong những năm tới.

Các mô hình thương mại điện tử phổ biến bao gồm:
- B2C (Business-to-Consumer): Doanh nghiệp bán cho người tiêu dùng
- C2C (Consumer-to-Consumer): Người tiêu dùng bán cho người tiêu dùng
- B2B (Business-to-Business): Doanh nghiệp bán cho doanh nghiệp
- O2O (Online-to-Offline): Kết hợp giữa online và offline"""
    add_paragraph(document, content_2_1)
    
    # 2.2 Giới thiệu Shopee
    add_heading(document, "2.2. Giới thiệu Shopee", level=2)
    
    content_2_2 = """Shopee là một nền tảng thương mại điện tử hàng đầu tại Đông Nam Á, được thành lập vào năm 2015 bởi Sea Group. Tại Việt Nam, Shopee đã trở thành ứng dụng mua sắm trực tuyến phổ biến nhất với hàng triệu người dùng và hàng trăm nghìn người bán.

**Đặc điểm nổi bật của Shopee:**
- Giao diện thân thiện, dễ sử dụng
- Hệ thống khuyến mãi và flash sale thường xuyên
- Tích hợp thanh toán và vận chuyển
- Hệ thống đánh giá và xếp hạng sản phẩm, người bán
- Tính năng livestream bán hàng
- Shopee API cho phép tích hợp và truy cập dữ liệu sản phẩm

**Cấu trúc dữ liệu sản phẩm trên Shopee:**
- Thông tin sản phẩm: Tên, mô tả, hình ảnh, giá, khuyến mãi
- Thông tin người bán: Tên shop, đánh giá, số lượng sản phẩm
- Thông tin đánh giá: Số sao, bình luận, hình ảnh đánh giá"""
    add_paragraph(document, content_2_2)
    
    # 2.3 Giới thiệu TikTok Shop
    add_heading(document, "2.3. Giới thiệu TikTok Shop", level=2)
    
    content_2_3 = """TikTok Shop là tính năng thương mại điện tử được tích hợp vào nền tảng TikTok, cho phép người dùng mua sắm trực tiếp từ các video và livestream. TikTok Shop tại Việt Nam đã phát triển nhanh chóng nhờ sự phổ biến của nền tảng TikTok.

**Đặc điểm nổi bật của TikTok Shop:**
- Tích hợp mua sắm vào trải nghiệm xem video
- Livestream bán hàng tương tác cao
- Nội dung video giới thiệu sản phẩm sinh động
- Cộng đồng người dùng lớn và tương tác tích cực
- Hệ thống gợi ý sản phẩm dựa trên thuật toán TikTok

**Cấu trúc dữ liệu sản phẩm trên TikTok Shop:**
- Thông tin sản phẩm: Tên, mô tả, video, hình ảnh, giá
- Thông tin người bán: Tài khoản TikTok, số lượng người theo dõi
- Tương tác: Lượt thích, bình luận, chia sẻ"""
    add_paragraph(document, content_2_3)
    
    # 2.4 Các nghiên cứu và ứng dụng liên quan
    add_heading(document, "2.4. Các nghiên cứu và ứng dụng liên quan", level=2)
    
    content_2_4 = """**2.4.1. Ứng dụng so sánh giá**

Các ứng dụng so sánh giá như PriceSpider, ShopSavvy, và các ứng dụng tương tự đã được phát triển để giúp người dùng so sánh giá sản phẩm giữa các nhà bán lẻ khác nhau. Tuy nhiên, các ứng dụng này chủ yếu tập trung vào thị trường quốc tế và chưa có nhiều ứng dụng chuyên biệt cho thị trường Việt Nam.

**2.4.2. Hệ thống gợi ý sản phẩm**

Hệ thống gợi ý (Recommendation System) là một lĩnh vực nghiên cứu quan trọng trong thương mại điện tử. Các phương pháp phổ biến bao gồm:
- Collaborative Filtering: Dựa trên hành vi của người dùng tương tự
- Content-Based Filtering: Dựa trên đặc điểm của sản phẩm
- Hybrid Approach: Kết hợp nhiều phương pháp

**2.4.3. Tích hợp đa nền tảng**

Việc tích hợp dữ liệu từ nhiều nền tảng thương mại điện tử là một thách thức do sự khác biệt về cấu trúc dữ liệu, API, và chính sách truy cập. Các nghiên cứu về data integration và API aggregation đã được thực hiện để giải quyết vấn đề này."""
    add_paragraph(document, content_2_4)
    
    # 2.5 Cơ sở khoa học và lý luận
    add_heading(document, "2.5. Cơ sở khoa học và lý luận", level=2)
    
    content_2_5 = """**2.5.1. Kiến trúc phần mềm**

Đề tài áp dụng kiến trúc phân tầng (Layered Architecture) và kiến trúc microservices để xây dựng hệ thống linh hoạt, dễ mở rộng và bảo trì. Hệ thống được chia thành các tầng:
- Presentation Layer: Giao diện người dùng
- Business Logic Layer: Xử lý nghiệp vụ
- Data Access Layer: Truy cập dữ liệu

**2.5.2. Công nghệ web hiện đại**

- **RESTful API**: Chuẩn giao tiếp giữa các thành phần của hệ thống
- **React**: Framework JavaScript cho xây dựng giao diện người dùng động
- **Node.js**: Môi trường runtime cho phát triển backend
- **Database**: Lưu trữ và quản lý dữ liệu

**2.5.3. Machine Learning và AI**

- **Hệ thống gợi ý**: Sử dụng các thuật toán machine learning để phân tích hành vi người dùng và đưa ra gợi ý sản phẩm phù hợp
- **Phân tích dữ liệu**: Xử lý và phân tích dữ liệu lớn từ nhiều nguồn

**2.5.4. UX/UI Design**

Áp dụng các nguyên tắc thiết kế giao diện người dùng hiện đại:
- User-Centered Design: Tập trung vào nhu cầu và trải nghiệm người dùng
- Responsive Design: Tối ưu cho nhiều thiết bị
- Accessibility: Đảm bảo khả năng tiếp cận cho mọi người dùng"""
    add_paragraph(document, content_2_5)
    
    add_page_break(document)

