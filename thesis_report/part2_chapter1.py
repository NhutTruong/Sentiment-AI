"""
Chương 1: Giới thiệu
"""
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from .utils import add_heading, add_paragraph, add_page_break

def create_chapter1(document):
    """Tạo Chương 1: Giới thiệu"""
    add_heading(document, "CHƯƠNG 1: GIỚI THIỆU", level=1)
    
    # 1.1 Lý do chọn đề tài
    add_heading(document, "1.1. Lý do chọn đề tài", level=2)
    
    content_1_1 = """Trong bối cảnh thương mại điện tử (E-commerce) đang phát triển mạnh mẽ tại Việt Nam, các nền tảng mua sắm trực tuyến như Shopee và TikTok Shop đã trở thành những kênh bán hàng quan trọng, thu hút hàng triệu người dùng mỗi ngày. Tuy nhiên, với sự đa dạng và phong phú của sản phẩm, khách hàng thường gặp nhiều khó khăn trong việc:

- Tìm kiếm và so sánh sản phẩm giữa các nền tảng khác nhau
- Đánh giá chất lượng và độ tin cậy của sản phẩm, người bán
- Theo dõi giá cả và nhận thông báo khi có khuyến mãi
- Quản lý danh sách sản phẩm yêu thích và lịch sử mua sắm
- Nhận được gợi ý sản phẩm phù hợp với nhu cầu và sở thích

Việc phải chuyển đổi giữa nhiều ứng dụng và website khác nhau để so sánh giá, đọc đánh giá, và tìm kiếm thông tin sản phẩm gây ra sự bất tiện và mất thời gian cho người dùng. Do đó, việc xây dựng một ứng dụng hỗ trợ khách hàng mua sắm tích hợp nhiều nền tảng là một nhu cầu thực tế và cấp thiết.

Đề tài "Xây dựng ứng dụng hỗ trợ khách hàng mua sắm qua các nền tảng Shopee, TikTok Shop" được chọn nhằm giải quyết những vấn đề trên, giúp người dùng có trải nghiệm mua sắm trực tuyến thuận tiện, hiệu quả và tiết kiệm thời gian hơn."""
    
    add_paragraph(document, content_1_1)
    
    # 1.2 Mục tiêu nghiên cứu
    add_heading(document, "1.2. Mục tiêu nghiên cứu", level=2)
    
    add_heading(document, "1.2.1. Mục tiêu tổng quát", level=3)
    content_1_2_1 = """Xây dựng một ứng dụng web hỗ trợ người dùng trong quá trình mua sắm trực tuyến trên các nền tảng Shopee và TikTok Shop, cung cấp các công cụ và tính năng giúp tối ưu hóa trải nghiệm mua sắm, tiết kiệm thời gian và chi phí."""
    add_paragraph(document, content_1_2_1)
    
    add_heading(document, "1.2.2. Mục tiêu cụ thể", level=3)
    content_1_2_2 = """- Phát triển hệ thống tích hợp dữ liệu từ Shopee và TikTok Shop, cho phép người dùng tìm kiếm và so sánh sản phẩm giữa các nền tảng.

- Xây dựng hệ thống theo dõi giá cả tự động, gửi thông báo khi giá sản phẩm thay đổi hoặc có khuyến mãi.

- Phát triển hệ thống gợi ý sản phẩm thông minh dựa trên lịch sử mua sắm, sở thích và hành vi của người dùng.

- Thiết kế giao diện người dùng thân thiện, dễ sử dụng, tối ưu cho cả desktop và mobile.

- Xây dựng hệ thống quản lý danh sách yêu thích, lịch sử tìm kiếm và mua sắm.

- Phát triển các công cụ phân tích và đánh giá sản phẩm, người bán để hỗ trợ quyết định mua hàng."""
    add_paragraph(document, content_1_2_2)
    
    # 1.3 Phạm vi và đối tượng nghiên cứu
    add_heading(document, "1.3. Phạm vi và đối tượng nghiên cứu", level=2)
    
    add_heading(document, "1.3.1. Phạm vi nghiên cứu", level=3)
    content_1_3_1 = """- Nền tảng: Tập trung vào hai nền tảng thương mại điện tử chính là Shopee và TikTok Shop tại thị trường Việt Nam.

- Chức năng: Ứng dụng tập trung vào các tính năng hỗ trợ mua sắm như tìm kiếm, so sánh, theo dõi giá, gợi ý sản phẩm, quản lý danh sách yêu thích.

- Đối tượng người dùng: Người tiêu dùng cá nhân có nhu cầu mua sắm trực tuyến trên các nền tảng Shopee và TikTok Shop.

- Công nghệ: Sử dụng các công nghệ web hiện đại như Node.js cho backend, React cho frontend, và các công cụ tích hợp API của các nền tảng thương mại điện tử."""
    add_paragraph(document, content_1_3_1)
    
    add_heading(document, "1.3.2. Đối tượng nghiên cứu", level=3)
    content_1_3_2 = """- Các nền tảng thương mại điện tử Shopee và TikTok Shop: Cơ chế hoạt động, API, cấu trúc dữ liệu sản phẩm.

- Hành vi mua sắm trực tuyến của người dùng: Nhu cầu, thói quen, và các vấn đề gặp phải khi mua sắm.

- Các công nghệ và kỹ thuật phát triển ứng dụng web hiện đại: RESTful API, React, Node.js, Database, Machine Learning cho hệ thống gợi ý."""
    add_paragraph(document, content_1_3_2)
    
    # 1.4 Ý nghĩa thực tiễn
    add_heading(document, "1.4. Ý nghĩa thực tiễn", level=2)
    
    content_1_4 = """Đề tài có ý nghĩa thực tiễn cao trong việc:

1. **Cải thiện trải nghiệm người dùng**: Giúp người dùng tiết kiệm thời gian và công sức khi mua sắm trực tuyến, cung cấp thông tin đầy đủ và chính xác để đưa ra quyết định mua hàng tốt hơn.

2. **Tối ưu hóa chi phí**: Hệ thống theo dõi giá và thông báo khuyến mãi giúp người dùng mua được sản phẩm với giá tốt nhất.

3. **Hỗ trợ quyết định mua hàng**: Các công cụ so sánh, đánh giá và phân tích giúp người dùng có cái nhìn tổng quan về sản phẩm và người bán trước khi quyết định.

4. **Nghiên cứu và phát triển**: Đề tài góp phần nghiên cứu về tích hợp đa nền tảng, hệ thống gợi ý, và trải nghiệm người dùng trong lĩnh vực thương mại điện tử.

5. **Ứng dụng công nghệ**: Áp dụng các công nghệ hiện đại như AI/ML, Big Data trong việc xây dựng hệ thống gợi ý và phân tích dữ liệu."""
    add_paragraph(document, content_1_4)
    
    add_page_break(document)

