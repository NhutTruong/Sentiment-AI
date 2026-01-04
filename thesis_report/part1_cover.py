"""
Phần 1: Trang bìa và Lời cảm ơn
"""
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from .config import THESIS_INFO
from .utils import add_page_break

def create_cover_page(document):
    """Tạo trang bìa"""
    # Tên trường
    p1 = document.add_paragraph()
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run1 = p1.add_run(THESIS_INFO["university"])
    run1.font.name = "Times New Roman"
    run1.font.size = Pt(16)
    run1.font.bold = True
    run1._element.rPr.rFonts.set(qn('w:eastAsia'), "Times New Roman")
    
    # Tên khoa
    p2 = document.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run2 = p2.add_run(THESIS_INFO["faculty"])
    run2.font.name = "Times New Roman"
    run2.font.size = Pt(16)
    run2.font.bold = True
    run2._element.rPr.rFonts.set(qn('w:eastAsia'), "Times New Roman")
    
    # Khoảng trống
    for _ in range(5):
        document.add_paragraph()
    
    # Đề tài
    p3 = document.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run3 = p3.add_run("KHÓA LUẬN TỐT NGHIỆP")
    run3.font.name = "Times New Roman"
    run3.font.size = Pt(16)
    run3.font.bold = True
    run3._element.rPr.rFonts.set(qn('w:eastAsia'), "Times New Roman")
    
    document.add_paragraph()
    
    p4 = document.add_paragraph()
    p4.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run4 = p4.add_run(THESIS_INFO["title"])
    run4.font.name = "Times New Roman"
    run4.font.size = Pt(16)
    run4.font.bold = True
    run4._element.rPr.rFonts.set(qn('w:eastAsia'), "Times New Roman")
    
    # Khoảng trống
    for _ in range(8):
        document.add_paragraph()
    
    # Thông tin sinh viên
    p5 = document.add_paragraph()
    p5.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run5 = p5.add_run(f"Sinh viên thực hiện: {THESIS_INFO['student_name']}")
    run5.font.name = "Times New Roman"
    run5.font.size = Pt(13)
    run5._element.rPr.rFonts.set(qn('w:eastAsia'), "Times New Roman")
    
    p6 = document.add_paragraph()
    p6.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run6 = p6.add_run(f"Mã số sinh viên: {THESIS_INFO['student_id']}")
    run6.font.name = "Times New Roman"
    run6.font.size = Pt(13)
    run6._element.rPr.rFonts.set(qn('w:eastAsia'), "Times New Roman")
    
    document.add_paragraph()
    
    p7 = document.add_paragraph()
    p7.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run7 = p7.add_run(f"Người hướng dẫn: {THESIS_INFO['advisor']}")
    run7.font.name = "Times New Roman"
    run7.font.size = Pt(13)
    run7._element.rPr.rFonts.set(qn('w:eastAsia'), "Times New Roman")
    
    # Khoảng trống
    for _ in range(8):
        document.add_paragraph()
    
    # Năm
    p8 = document.add_paragraph()
    p8.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run8 = p8.add_run(THESIS_INFO["year"])
    run8.font.name = "Times New Roman"
    run8.font.size = Pt(13)
    run8.font.bold = True
    run8._element.rPr.rFonts.set(qn('w:eastAsia'), "Times New Roman")
    
    add_page_break(document)

def create_acknowledgment(document):
    """Tạo trang Lời cảm ơn"""
    heading = document.add_heading("LỜI CẢM ƠN", 0)
    heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in heading.runs:
        run.font.name = "Times New Roman"
        run.font.size = Pt(16)
        run.font.bold = True
        run._element.rPr.rFonts.set(qn('w:eastAsia'), "Times New Roman")
    
    document.add_paragraph()
    
    acknowledgment_text = """Trước tiên, em xin gửi lời cảm ơn chân thành và sâu sắc đến {advisor} - người đã tận tình hướng dẫn, chỉ bảo em trong suốt quá trình thực hiện khóa luận tốt nghiệp này.

Em xin chân thành cảm ơn các thầy cô trong khoa {faculty} đã truyền đạt những kiến thức quý báu, tạo nền tảng vững chắc để em có thể hoàn thành đề tài này.

Em cũng xin cảm ơn gia đình, bạn bè đã luôn động viên, hỗ trợ em trong quá trình học tập và nghiên cứu.

Cuối cùng, em xin cảm ơn tất cả những người đã giúp đỡ em hoàn thành khóa luận này.

Mặc dù đã cố gắng hết sức, nhưng do hạn chế về thời gian và kinh nghiệm, khóa luận không tránh khỏi những thiếu sót. Em rất mong nhận được sự đóng góp ý kiến của các thầy cô và bạn đọc để khóa luận được hoàn thiện hơn.

Em xin chân thành cảm ơn!""".format(
        advisor=THESIS_INFO["advisor"],
        faculty=THESIS_INFO["faculty"]
    )
    
    paragraphs = acknowledgment_text.split('\n\n')
    for para_text in paragraphs:
        p = document.add_paragraph()
        run = p.add_run(para_text.strip())
        run.font.name = "Times New Roman"
        run.font.size = Pt(13)
        run._element.rPr.rFonts.set(qn('w:eastAsia'), "Times New Roman")
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.first_line_indent = Pt(27.5)
        document.add_paragraph()
    
    add_page_break(document)

