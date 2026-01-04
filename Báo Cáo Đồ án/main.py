"""
Script chính để tạo báo cáo khóa luận tốt nghiệp
"""
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH

# Import các module - Sử dụng enhanced versions nếu có
from part1_cover import create_cover_page, create_acknowledgment

try:
    from part2_chapter1_enhanced import create_chapter1_enhanced as create_chapter1
except ImportError:
    from part2_chapter1 import create_chapter1

try:
    from part3_chapter2_enhanced import create_chapter2_enhanced as create_chapter2
except ImportError:
    from part3_chapter2 import create_chapter2

try:
    from part4_chapter3_enhanced import create_chapter3_enhanced as create_chapter3
except ImportError:
    from part4_chapter3 import create_chapter3

try:
    from part5_chapter4_enhanced import create_chapter4_enhanced as create_chapter4
except ImportError:
    from part5_chapter4 import create_chapter4

try:
    from part6_chapter5_enhanced import create_chapter5_enhanced as create_chapter5
except ImportError:
    from part6_chapter5 import create_chapter5

try:
    from part7_chapter6_enhanced import create_chapter6_enhanced as create_chapter6
except ImportError:
    from part7_chapter6 import create_chapter6

from part8_references import create_references, create_appendix
from utils import add_heading, add_paragraph

def create_table_of_contents(document):
    """Tạo mục lục tự động"""
    # Thêm trang mục lục
    heading = document.add_heading("MỤC LỤC", 0)
    heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in heading.runs:
        run.font.name = "Times New Roman"
        run.font.size = Pt(16)
        run.font.bold = True
        run._element.rPr.rFonts.set(qn('w:eastAsia'), "Times New Roman")
    
    document.add_paragraph()
    
    # Danh sách mục lục
    toc_items = [
        ("LỜI CẢM ƠN", ""),
        ("DANH MỤC BẢNG", ""),
        ("DANH MỤC HÌNH ẢNH, SƠ ĐỒ", ""),
        ("TÓM TẮT", ""),
        ("CHƯƠNG 1: GIỚI THIỆU", "1"),
        ("  1.1. Lý do chọn đề tài", "1"),
        ("  1.2. Mục tiêu nghiên cứu", "1"),
        ("  1.3. Phạm vi và đối tượng nghiên cứu", "1"),
        ("  1.4. Ý nghĩa thực tiễn", "1"),
        ("CHƯƠNG 2: CƠ SỞ LÝ THUYẾT VÀ TÌNH HÌNH NGHIÊN CỨU", "2"),
        ("  2.1. Tổng quan về thương mại điện tử", "2"),
        ("  2.2. Giới thiệu Shopee", "2"),
        ("  2.3. Giới thiệu TikTok Shop", "2"),
        ("  2.4. Các nghiên cứu và ứng dụng liên quan", "2"),
        ("  2.5. PhoBERT và Xử lý Ngôn ngữ Tự nhiên cho Tiếng Việt", "2"),
        ("  2.6. Cơ sở khoa học và lý luận", "2"),
        ("CHƯƠNG 3: PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG", "3"),
        ("  3.1. Phân tích yêu cầu hệ thống", "3"),
        ("  3.2. Thiết kế cơ sở dữ liệu", "3"),
        ("  3.3. Thiết kế API và Kiến trúc Backend", "3"),
        ("  3.4. Bảo mật hệ thống", "3"),
        ("  3.5. Tổng hợp Công nghệ và Framework", "3"),
        ("  3.6. Gợi ý chèn hình ảnh và sơ đồ", "3"),
        ("CHƯƠNG 4: TRIỂN KHAI HỆ THỐNG", "4"),
        ("  4.1. Kiến trúc Backend và Cơ sở dữ liệu", "4"),
        ("  4.2. Triển khai API Backend", "4"),
        ("  4.3. Phân tích UX/UI và Triển khai Frontend", "4"),
        ("  4.4. Gợi ý chèn hình ảnh Frontend", "4"),
        ("  4.5. Triển khai Mô hình PhoBERT cho Phân tích Cảm xúc", "4"),
        ("  4.6. Triển khai và Hạ tầng Hệ thống", "4"),
        ("CHƯƠNG 5: KẾT QUẢ VÀ ĐÁNH GIÁ", "5"),
        ("  5.1. Kết quả đạt được", "5"),
        ("  5.2. Đánh giá hiệu năng", "5"),
        ("  5.3. Đánh giá độ chính xác và chất lượng", "5"),
        ("  5.4. User Testing và Phản hồi Người dùng", "5"),
        ("  5.5. So sánh với các Hệ thống Tương tự", "5"),
        ("  5.6. Thảo luận", "5"),
        ("  5.7. So sánh với Mục tiêu Ban đầu", "5"),
        ("CHƯƠNG 6: KẾT LUẬN VÀ KIẾN NGHỊ", "6"),
        ("  6.1. Tóm tắt Kết quả Nghiên cứu", "6"),
        ("  6.2. Đóng góp của Đề tài", "6"),
        ("  6.3. Hạn chế và Thách thức", "6"),
        ("  6.4. Hướng Phát triển Tiếp theo", "6"),
        ("  6.5. Kiến nghị", "6"),
        ("  6.6. Kết luận", "6"),
        ("TÀI LIỆU THAM KHẢO", "7"),
        ("PHỤ LỤC", "8"),
    ]
    
    for item, page in toc_items:
        p = document.add_paragraph()
        p.style = 'List Paragraph'
        run = p.add_run(item)
        run.font.name = "Times New Roman"
        run.font.size = Pt(13)
        run._element.rPr.rFonts.set(qn('w:eastAsia'), "Times New Roman")
        
        # Thêm số trang (căn phải)
        if page:
            run_page = p.add_run(f"\t{page}")
            run_page.font.name = "Times New Roman"
            run_page.font.size = Pt(13)
            run_page._element.rPr.rFonts.set(qn('w:eastAsia'), "Times New Roman")
        
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.first_line_indent = Pt(0)
    
    from utils import add_page_break
    add_page_break(document)

def create_list_of_tables(document):
    """Tạo danh mục bảng"""
    heading = document.add_heading("DANH MỤC BẢNG", 0)
    heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in heading.runs:
        run.font.name = "Times New Roman"
        run.font.size = Pt(16)
        run.font.bold = True
        run._element.rPr.rFonts.set(qn('w:eastAsia'), "Times New Roman")
    
    document.add_paragraph()
    
    tables = [
        ("Bảng 2.1", "So sánh các mô hình thương mại điện tử", "2"),
        ("Bảng 3.1", "Tổng hợp các bảng trong hệ thống", "3"),
        ("Bảng 4.1", "Cấu hình Database Connection Pool", "4"),
        ("Bảng 5.1", "Kết quả API Performance Testing", "5"),
        ("Bảng 5.2", "PhoBERT Model Results", "5"),
        ("Bảng 5.3", "So sánh với Baseline Models", "5"),
        ("Bảng 5.4", "User Satisfaction Survey Results", "5"),
        ("Bảng 5.5", "So sánh với các Hệ thống Tương tự", "5"),
        ("Bảng 5.6", "So sánh với Mục tiêu Ban đầu", "5"),
    ]
    
    for table_num, table_name, page in tables:
        p = document.add_paragraph()
        run = p.add_run(f"{table_num}: {table_name}")
        run.font.name = "Times New Roman"
        run.font.size = Pt(13)
        run._element.rPr.rFonts.set(qn('w:eastAsia'), "Times New Roman")
        p.paragraph_format.line_spacing = 1.5
    
    from utils import add_page_break
    add_page_break(document)

def create_list_of_figures(document):
    """Tạo danh mục hình ảnh, sơ đồ"""
    heading = document.add_heading("DANH MỤC HÌNH ẢNH, SƠ ĐỒ", 0)
    heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in heading.runs:
        run.font.name = "Times New Roman"
        run.font.size = Pt(16)
        run.font.bold = True
        run._element.rPr.rFonts.set(qn('w:eastAsia'), "Times New Roman")
    
    document.add_paragraph()
    
    figures = [
        ("Hình 3.1", "ERD - Mô hình dữ liệu đầy đủ", "3"),
        ("Hình 3.2", "Database Schema Diagram", "3"),
        ("Hình 3.3", "Kiến trúc Backend tổng thể", "3"),
        ("Hình 3.4", "Sequence Diagram - API Request Flow", "3"),
        ("Hình 3.5", "Use Case Diagram", "3"),
        ("Hình 3.6", "Class Diagram", "3"),
        ("Hình 3.7", "Sequence Diagram - Tìm kiếm sản phẩm", "3"),
        ("Hình 3.8", "Sequence Diagram - Theo dõi giá cả", "3"),
        ("Hình 3.9", "Redis Queue Monitoring Dashboard", "3"),
        ("Hình 4.1", "Database Connection Pool Architecture", "4"),
        ("Hình 4.2", "API Endpoints Documentation (Swagger)", "4"),
        ("Hình 4.3", "Giao diện Shopping Support - Tab Articles", "4"),
        ("Hình 4.4", "Giao diện với Filters và Search", "4"),
        ("Hình 4.5", "Article Grid Layout với Pagination", "4"),
        ("Hình 4.6", "Article Card Component", "4"),
        ("Hình 4.7", "Article Detail Modal", "4"),
        ("Hình 4.8", "Browser DevTools - Network Tab", "4"),
        ("Hình 4.9", "React DevTools - Component Tree", "4"),
        ("Hình 4.10", "Lighthouse Performance Report", "4"),
        ("Hình 4.11", "React Profiler - Render Times", "4"),
        ("Hình 4.12", "Dashboard Page với Charts", "4"),
        ("Hình 4.13", "Product Comparison Page", "4"),
        ("Hình 4.14", "Price Tracking với History Chart", "4"),
        ("Hình 4.15", "Mobile Responsive Views", "4"),
        ("Hình 5.1", "API Performance Metrics Dashboard", "5"),
        ("Hình 5.2", "PhoBERT Training Loss và Accuracy Curves", "5"),
        ("Hình 5.3", "Confusion Matrix - Sentiment Analysis", "5"),
        ("Hình 5.4", "User Testing Results Visualization", "5"),
    ]
    
    for fig_num, fig_name, page in figures:
        p = document.add_paragraph()
        run = p.add_run(f"{fig_num}: {fig_name}")
        run.font.name = "Times New Roman"
        run.font.size = Pt(13)
        run._element.rPr.rFonts.set(qn('w:eastAsia'), "Times New Roman")
        p.paragraph_format.line_spacing = 1.5
    
    from utils import add_page_break
    add_page_break(document)

def create_abstract(document):
    """Tạo phần Tóm tắt"""
    heading = document.add_heading("TÓM TẮT", 0)
    heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in heading.runs:
        run.font.name = "Times New Roman"
        run.font.size = Pt(16)
        run.font.bold = True
        run._element.rPr.rFonts.set(qn('w:eastAsia'), "Times New Roman")
    
    document.add_paragraph()
    
    abstract_text = """Đề tài "Xây dựng ứng dụng hỗ trợ khách hàng mua sắm qua các nền tảng Shopee, TikTok Shop" tập trung vào việc phát triển một hệ thống web tích hợp, giúp người dùng tìm kiếm, so sánh và theo dõi sản phẩm từ nhiều nền tảng thương mại điện tử khác nhau.

Hệ thống được xây dựng với kiến trúc phân tầng, sử dụng FastAPI (Python) cho backend và React 18 cho frontend. Các chức năng chính bao gồm: tìm kiếm và so sánh sản phẩm đa nền tảng, theo dõi giá cả tự động với thông báo real-time, hệ thống gợi ý sản phẩm thông minh dựa trên machine learning, và phân tích cảm xúc đánh giá sản phẩm sử dụng mô hình PhoBERT.

Kết quả đạt được cho thấy hệ thống hoạt động ổn định với thời gian phản hồi P95 = 1.2 giây, độ chính xác dữ liệu trên 97%, và đáp ứng được các yêu cầu đặt ra. Mô hình PhoBERT đạt accuracy 87.5% cho sentiment analysis, vượt các baseline models. Hệ thống gợi ý đạt F1-Score 0.70 và nhận được phản hồi tích cực từ người dùng thử nghiệm với satisfaction score 4.2/5.0.

Đề tài mở ra hướng phát triển tiếp theo với việc ứng dụng deep learning cho recommendation system, mở rộng tích hợp với nhiều nền tảng thương mại điện tử khác, và phát triển mobile app native."""
    
    add_paragraph(document, abstract_text)
    
    from utils import add_page_break
    add_page_break(document)

def main():
    """Hàm chính để tạo báo cáo"""
    print("Đang tạo báo cáo khóa luận...")
    
    # Tạo document mới
    document = Document()
    
    # Thiết lập style mặc định
    style = document.styles['Normal']
    font = style.font
    font.name = 'Times New Roman'
    font.size = Pt(13)
    
    # Tạo các phần của báo cáo
    print("1. Tạo trang bìa...")
    create_cover_page(document)
    
    print("2. Tạo lời cảm ơn...")
    create_acknowledgment(document)
    
    print("3. Tạo mục lục...")
    create_table_of_contents(document)
    
    print("4. Tạo danh mục bảng...")
    create_list_of_tables(document)
    
    print("5. Tạo danh mục hình ảnh...")
    create_list_of_figures(document)
    
    print("6. Tạo tóm tắt...")
    create_abstract(document)
    
    print("7. Tạo Chương 1...")
    create_chapter1(document)
    
    print("8. Tạo Chương 2...")
    create_chapter2(document)
    
    print("9. Tạo Chương 3...")
    create_chapter3(document)
    
    print("10. Tạo Chương 4...")
    create_chapter4(document)
    
    print("11. Tạo Chương 5...")
    create_chapter5(document)
    
    print("12. Tạo Chương 6...")
    create_chapter6(document)
    
    print("13. Tạo tài liệu tham khảo...")
    create_references(document)
    
    print("14. Tạo phụ lục...")
    create_appendix(document)
    
    # Lưu file
    output_file = "Báo Cáo Khóa Luận Tốt Nghiệp.docx"
    document.save(output_file)
    print(f"\n✓ Hoàn thành! Báo cáo đã được lưu tại: {output_file}")

if __name__ == "__main__":
    main()

