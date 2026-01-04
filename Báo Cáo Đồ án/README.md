# Hệ thống tạo Báo cáo Khóa luận Tốt nghiệp

Hệ thống này tự động tạo báo cáo khóa luận tốt nghiệp dưới dạng file Word (.docx) với đề tài "Xây dựng ứng dụng hỗ trợ khách hàng mua sắm qua các nền tảng Shopee, TikTok Shop".

## Cấu trúc thư mục

```
Báo Cáo Đồ án/
├── __init__.py              # Module init
├── config.py                # Cấu hình chung (thông tin sinh viên, đề tài)
├── utils.py                 # Các hàm tiện ích định dạng
├── part1_cover.py           # Trang bìa và Lời cảm ơn
├── part2_chapter1.py        # Chương 1: Giới thiệu
├── part3_chapter2.py       # Chương 2: Cơ sở lý thuyết
├── part4_chapter3.py       # Chương 3: Phân tích và thiết kế
├── part5_chapter4.py       # Chương 4: Triển khai hệ thống
├── part6_chapter5.py       # Chương 5: Kết quả và đánh giá
├── part7_chapter6.py       # Chương 6: Kết luận và kiến nghị
├── part8_references.py     # Tài liệu tham khảo và Phụ lục
├── main.py                 # Script chính để tạo báo cáo
├── requirements.txt        # Dependencies
└── README.md              # Hướng dẫn sử dụng
```

## Cài đặt

1. Cài đặt Python 3.7 trở lên

2. Cài đặt các thư viện cần thiết:
```bash
pip install -r requirements.txt
```

## Sử dụng

1. Chỉnh sửa thông tin trong file `config.py` nếu cần:
   - Tên trường, khoa
   - Tên đề tài
   - Họ tên sinh viên, mã số
   - Người hướng dẫn
   - Năm thực hiện

2. Chạy script chính:
```bash
cd "Báo Cáo Đồ án"
python main.py
```

3. File Word sẽ được tạo với tên: `Báo Cáo Khóa Luận Tốt Nghiệp.docx`

## Nội dung báo cáo

Báo cáo bao gồm các phần sau:

1. **Trang bìa**: Thông tin trường, khoa, đề tài, sinh viên, người hướng dẫn
2. **Lời cảm ơn**
3. **Mục lục**: Tự động tạo
4. **Danh mục bảng**: Danh sách các bảng trong báo cáo
5. **Danh mục hình ảnh, sơ đồ**: Danh sách các hình ảnh và sơ đồ
6. **Tóm tắt (Abstract)**: Tóm tắt nội dung báo cáo
7. **Chương 1: Giới thiệu**
   - Lý do chọn đề tài
   - Mục tiêu nghiên cứu
   - Phạm vi và đối tượng nghiên cứu
   - Ý nghĩa thực tiễn
8. **Chương 2: Cơ sở lý thuyết và tình hình nghiên cứu**
   - Tổng quan về thương mại điện tử
   - Giới thiệu Shopee, TikTok Shop
   - Các nghiên cứu liên quan
   - Cơ sở khoa học và lý luận
9. **Chương 3: Phân tích và thiết kế hệ thống**
   - Yêu cầu chức năng và phi chức năng
   - Use Case Diagram
   - Class Diagram
   - Sequence Diagram
   - Kiến trúc hệ thống
   - ERD
10. **Chương 4: Triển khai hệ thống**
    - Công nghệ sử dụng
    - Thiết kế Backend
    - Thiết kế Frontend
    - Các mô hình hỗ trợ
    - Demo chức năng
11. **Chương 5: Kết quả và đánh giá**
    - Kết quả đạt được
    - Đánh giá hiệu năng
    - Đánh giá độ chính xác
    - So sánh với mục tiêu
    - Ưu điểm và hạn chế
12. **Chương 6: Kết luận và kiến nghị**
    - Tóm tắt kết quả
    - Hướng phát triển tiếp theo
    - Kiến nghị
13. **Tài liệu tham khảo**: Danh sách tài liệu tham khảo
14. **Phụ lục**: Các sơ đồ, hình ảnh, mã nguồn mẫu

## Định dạng

- Font: Times New Roman
- Cỡ chữ: 13pt
- Giãn dòng: 1.5
- Đánh số chương, mục, tiểu mục tự động

## Lưu ý

- Các sơ đồ (Use Case, Class Diagram, Sequence Diagram, ERD) cần được tạo riêng và chèn vào báo cáo dưới dạng hình ảnh
- Screenshots giao diện cần được chèn vào phần Phụ lục
- Có thể chỉnh sửa nội dung trong các file part*.py để phù hợp với đề tài cụ thể

## Tùy chỉnh

Để tùy chỉnh nội dung, chỉnh sửa các file tương ứng:
- `part1_cover.py`: Trang bìa và lời cảm ơn
- `part2_chapter1.py`: Chương 1
- `part3_chapter2.py`: Chương 2
- `part4_chapter3.py`: Chương 3
- `part5_chapter4.py`: Chương 4
- `part6_chapter5.py`: Chương 5
- `part7_chapter6.py`: Chương 6
- `part8_references.py`: Tài liệu tham khảo và phụ lục

## Hỗ trợ

Nếu gặp vấn đề, vui lòng kiểm tra:
1. Python version (cần 3.7+)
2. Đã cài đặt đầy đủ dependencies
3. Đường dẫn file và thư mục đúng

