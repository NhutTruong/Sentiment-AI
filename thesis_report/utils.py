"""
Các hàm tiện ích để định dạng văn bản trong Word
"""
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn

def setup_paragraph_style(paragraph, font_name="Times New Roman", font_size=13, 
                         line_spacing=1.5, alignment=None, bold=False, italic=False):
    """Thiết lập định dạng cho đoạn văn"""
    run = paragraph.runs[0] if paragraph.runs else paragraph.add_run()
    
    # Font chữ
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run._element.rPr.rFonts.set(qn('w:eastAsia'), font_name)
    
    # Đậm, nghiêng
    run.font.bold = bold
    run.font.italic = italic
    
    # Căn lề
    if alignment:
        paragraph.alignment = alignment
    
    # Giãn dòng
    paragraph_format = paragraph.paragraph_format
    paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    paragraph_format.line_spacing = line_spacing
    
    return paragraph

def add_heading(document, text, level=1):
    """Thêm tiêu đề"""
    heading = document.add_heading(text, level=level)
    for run in heading.runs:
        run.font.name = "Times New Roman"
        run.font.size = Pt(14 if level == 1 else 13)
        run._element.rPr.rFonts.set(qn('w:eastAsia'), "Times New Roman")
    return heading

def add_paragraph(document, text, font_name="Times New Roman", font_size=13, 
                 line_spacing=1.5, alignment=None, bold=False, italic=False):
    """Thêm đoạn văn với định dạng"""
    paragraph = document.add_paragraph()
    run = paragraph.add_run(text)
    
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run._element.rPr.rFonts.set(qn('w:eastAsia'), font_name)
    run.font.bold = bold
    run.font.italic = italic
    
    if alignment:
        paragraph.alignment = alignment
    
    paragraph_format = paragraph.paragraph_format
    paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    paragraph_format.line_spacing = line_spacing
    paragraph_format.first_line_indent = Pt(27.5)  # Thụt đầu dòng 0.5cm
    
    return paragraph

def add_page_break(document):
    """Thêm ngắt trang"""
    document.add_page_break()

