"""
Seed Shopping Support Data - Professional, engaging shopping tips and knowledge articles
Run this script to populate database with high-quality, customer-attracting content
"""

import os
import sys
from pathlib import Path
from datetime import datetime, timedelta
import random

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.db import SessionLocal
from backend.models import ShoppingTip, KnowledgeArticle, User
from sqlalchemy import func
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Professional shopping tips data
SHOPPING_TIPS = [
    # Fashion Tips
    {
        "title": "10 Bí Quyết Mix Đồ Thời Trang Mùa Hè Siêu Xinh",
        "content": """Mùa hè đến rồi! Bạn muốn tỏa sáng với những bộ cánh thời thượng? Hãy thử ngay 10 bí quyết mix đồ này:

1. **Chọn chất liệu thoáng mát**: Cotton, linen, lụa là lựa chọn hoàn hảo
2. **Tôn dáng với quần culottes**: Vừa thoải mái vừa thanh lịch
3. **Mix màu pastel**: Hồng, xanh mint, vàng nhạt tạo cảm giác tươi mát
4. **Đừng quên phụ kiện**: Kính râm, mũ rộng vành, túi xách hợp tone
5. **Áo sơ mi trắng là must-have**: Dễ mix với mọi item khác
6. **Váy midi cho nữ công sở**: Vừa chuyên nghiệp vừa nữ tính
7. **Giày sneaker cho chuyến du lịch**: Vừa đẹp vừa tiện lợi
8. **Layer với áo khoác nhẹ**: Sẵn sàng cho thời tiết thay đổi
9. **Chọn quần short đúng form**: Trên gối 5-7cm là chuẩn nhất
10. **Mix pattern một cách thông minh**: Stripes + floral, hoa nhỏ + sọc to

Nhớ luôn chọn size phù hợp và tự tin thể hiện phong cách riêng nhé! ✨""",
        "category": "fashion",
        "icon": "👗",
        "priority": 10
    },
    {
        "title": "Cách Chọn Giày Dép Phù Hợp Cho Từng Dịp",
        "content": """Giày dép không chỉ là phụ kiện, mà còn thể hiện phong cách và sự tự tin của bạn. Dưới đây là bí kíp chọn giày hoàn hảo:

**Cho công sở:**
- Giày cao gót 5-7cm: Vừa thanh lịch vừa không quá cao
- Loafers, ballet flats: Thoải mái cho cả ngày dài
- Màu đen, nude, nâu: Dễ phối đồ

**Cho dạo phố:**
- Sneaker, mules: Tiện lợi và trendy
- Chọn đế có độ đàn hồi tốt để bảo vệ chân
- Màu sắc theo xu hướng: Trắng, pastel, neon

**Cho sự kiện:**
- Heels cao hơn: Tạo dáng đẹp và quyến rũ
- Giày có chi tiết trang trí: Lấp lánh, sequin
- Màu sắc nổi bật: Đỏ, vàng, bạc

**Lưu ý quan trọng:**
✅ Đo chân vào cuối ngày (chân to nhất)
✅ Mua vào buổi chiều để chọn size chính xác
✅ Thử cả hai chân, chọn size theo chân to hơn
✅ Đi lại thử trong cửa hàng, không chỉ đứng
✅ Kiểm tra chất liệu và độ thoáng khí

Đầu tư một đôi giày chất lượng sẽ phục vụ bạn lâu dài! 👠""",
        "category": "fashion",
        "icon": "👠",
        "priority": 9
    },
    {
        "title": "5 Cách Chọn Áo Sơ Mi Công Sở Không Bao Giờ Lỗi Mốt",
        "content": """Áo sơ mi công sở là item không thể thiếu trong tủ đồ. Để luôn chuyên nghiệp và thanh lịch:

**1. Chọn chất liệu:**
- Polyester + Spandex: Ít nhăn, dễ giữ form
- Cotton 100%: Thoáng mát nhưng dễ nhăn
- Satin, silk: Sang trọng cho sự kiện

**2. Form dáng:**
- Regular fit: Phù hợp mọi dáng người
- Slim fit: Trẻ trung, hiện đại
- Oversize: Trendy nhưng cần mix cẩn thận

**3. Màu sắc cơ bản:**
- Trắng: Must-have, dễ phối
- Xanh nhạt: Thanh lịch, chuyên nghiệp
- Sọc: Tạo cảm giác cao, gọn gàng
- Pastel: Nữ tính, hiện đại

**4. Chi tiết:**
- Cổ: Collar cứng cho formal, mềm cho casual
- Tay áo: Dài tay cho mùa lạnh, ngắn tay cho mùa hè
- Khuy cúc: Kiểm tra chất lượng, dễ cài mở

**5. Bảo quản:**
- Giặt bằng nước lạnh
- Treo bằng móc để tránh nhăn
- Ủi ở nhiệt độ vừa phải

Với 5 tips này, bạn sẽ luôn có những chiếc áo sơ mi đẹp và bền! 👔""",
        "category": "fashion",
        "icon": "👔",
        "priority": 8
    },
    
    # Electronics Tips
    {
        "title": "Checklist Trước Khi Mua Điện Thoại Mới",
        "content": """Mua điện thoại là khoản đầu tư lớn. Đừng vội vàng, hãy check kỹ những điểm sau:

**✅ Màn hình:**
- Kích thước phù hợp: 6.1-6.7 inch cho đa số người dùng
- Độ phân giải: Full HD+ trở lên
- Công nghệ: OLED, AMOLED cho màu sắc đẹp hơn
- Tần số quét: 90Hz+ cho mượt mà

**✅ Hiệu năng:**
- Chip xử lý: Snapdragon, A-series, Dimensity mới nhất
- RAM: Tối thiểu 6GB, khuyến nghị 8GB+
- Bộ nhớ: 128GB+ hoặc có khe cắm thẻ nhớ

**✅ Camera:**
- Camera chính: Tối thiểu 48MP, có OIS
- Camera góc rộng: Cần thiết cho chụp phong cảnh
- Camera selfie: Chất lượng tốt cho video call
- Tính năng: Night mode, portrait mode, HDR

**✅ Pin & Sạc:**
- Dung lượng pin: 4000mAh+ cho dùng cả ngày
- Sạc nhanh: 25W+ tiết kiệm thời gian
- Sạc không dây: Tiện lợi nếu có

**✅ Tính năng khác:**
- 5G: Cho tốc độ mạng nhanh
- Chống nước: IP67/IP68 cho an tâm
- Cảm biến vân tay/face unlock: Bảo mật tiện lợi

**💡 Mẹo:**
- Đợi sale: Black Friday, 11/11, Tết có giảm giá lớn
- So sánh giá nhiều nơi: Shopee, Tiki, FPT Shop, CellphoneS
- Đọc review thật từ người dùng
- Thử máy tại cửa hàng trước khi quyết định

Chọn đúng chiếc điện thoại sẽ phục vụ bạn 2-3 năm! 📱""",
        "category": "electronics",
        "icon": "📱",
        "priority": 10
    },
    {
        "title": "7 Tiêu Chí Chọn Laptop Phù Hợp Với Nhu Cầu",
        "content": """Laptop là công cụ quan trọng cho công việc và học tập. Hãy chọn đúng nhu cầu:

**1. Dùng cho văn phòng/đi học:**
- CPU: Intel Core i5 hoặc AMD Ryzen 5
- RAM: 8GB (tối thiểu), 16GB (khuyến nghị)
- Ổ cứng: SSD 256GB+, nhanh hơn HDD rất nhiều
- Màn hình: 14-15.6 inch, Full HD

**2. Thiết kế đồ họa/video:**
- CPU: Intel Core i7/i9 hoặc AMD Ryzen 7/9
- RAM: 16GB+, càng nhiều càng tốt
- Card đồ họa: NVIDIA RTX hoặc AMD Radeon
- Màn hình: 4K, màu sắc chính xác

**3. Gaming:**
- CPU: Intel Core i7+ hoặc AMD Ryzen 7+
- GPU: NVIDIA RTX 3060+ hoặc AMD RX 6600+
- RAM: 16GB+
- Màn hình: 144Hz+ cho mượt mà

**4. Pin & Trọng lượng:**
- Laptop văn phòng: Pin 8-10 giờ, 1.2-1.5kg
- Laptop gaming: Pin 4-6 giờ, 2-2.5kg

**5. Cổng kết nối:**
- USB-C/Thunderbolt: Cho sạc và kết nối
- HDMI: Cho kết nối màn hình ngoài
- Đầy đủ USB-A: Cho chuột, USB

**6. Bàn phím & Trackpad:**
- Thử cảm giác gõ: Phím có độ nảy tốt
- Trackpad lớn, nhạy: Cho làm việc mượt

**7. Hãng uy tín:**
- Lenovo ThinkPad: Bền, chuyên nghiệp
- Dell XPS: Đẹp, màn hình tốt
- MacBook: Hệ sinh thái Apple
- ASUS, HP: Đa dạng giá cả

**💡 Lưu ý:**
- Nâng cấp sau: RAM, ổ cứng có thể nâng cấp
- Bảo hành: Tối thiểu 12 tháng
- So sánh giá và cấu hình nhiều nơi

Đầu tư đúng laptop sẽ giúp công việc hiệu quả hơn! 💻""",
        "category": "electronics",
        "icon": "💻",
        "priority": 9
    },
    
    # Beauty Tips
    {
        "title": "Quy Trình Skincare Buổi Sáng & Tối Chuẩn Chuyên Gia",
        "content": """Chăm sóc da đúng cách sẽ giúp bạn có làn da khỏe đẹp. Đây là quy trình chuẩn:

**🌅 Buổi sáng (5 bước):**
1. **Sữa rửa mặt nhẹ**: Làm sạch bã nhờn ban đêm
2. **Toner**: Cân bằng độ pH, se khít lỗ chân lông
3. **Serum Vitamin C**: Chống oxy hóa, làm sáng da
4. **Kem dưỡng ẩm**: Giữ nước cho da
5. **Kem chống nắng SPF 50+**: BẮT BUỘC mỗi ngày!

**🌙 Buổi tối (6-7 bước):**
1. **Tẩy trang**: Nếu có makeup, dùng dầu/sữa tẩy trang
2. **Sữa rửa mặt**: Làm sạch sâu bụi bẩn, dầu thừa
3. **Toner**: Cân bằng da
4. **Serum điều trị**: Retinol (tối), AHA/BHA (2-3 lần/tuần)
5. **Kem mắt**: Chống quầng thâm, nếp nhăn
6. **Kem dưỡng ẩm**: Phục hồi da qua đêm
7. **Face oil (tùy chọn)**: Khóa ẩm cho da khô

**✨ Tips quan trọng:**
- Chọn sản phẩm phù hợp loại da: Dầu, khô, hỗn hợp, nhạy cảm
- Kiên trì: Thấy kết quả sau 4-8 tuần
- Đơn giản hóa: Không cần quá nhiều bước
- Patch test: Thử sản phẩm mới trên vùng da nhỏ trước
- Uống đủ nước: 2-2.5 lít/ngày

**🎯 Thành phần tốt:**
- Hyaluronic Acid: Giữ ẩm
- Niacinamide: Se khít lỗ chân lông
- Retinol: Chống lão hóa
- Vitamin C: Làm sáng da
- Ceramides: Phục hồi hàng rào da

Hãy bắt đầu với quy trình đơn giản và điều chỉnh theo nhu cầu da bạn! ✨""",
        "category": "beauty",
        "icon": "✨",
        "priority": 10
    },
    {
        "title": "Cách Chọn Son Môi Phù Hợp Với Màu Da",
        "content": """Son môi đúng tone sẽ khiến bạn rạng rỡ hơn rất nhiều! Đây là bí kíp chọn màu:

**Cho da trắng (skin tone cool):**
- Đỏ: Cherry red, berry red
- Hồng: Dusty pink, rose
- Nude: Nude với tông hồng
- Tránh: Cam đậm, nude quá vàng

**Cho da vàng (skin tone warm):**
- Đỏ: Cam đỏ, đỏ tươi
- Hồng: Peach, coral
- Nude: Nude với tông cam
- Tránh: Hồng phấn quá lạnh

**Cho da nâu/đen:**
- Đỏ: Đỏ đậm, burgundy
- Nude: Nude sẫm, brown
- Berry: Đỏ mận, đỏ rượu vang
- Tránh: Nude quá sáng, hồng phấn

**💄 Loại son:**
- **Matte**: Lâu trôi, không bóng
- **Satin**: Vừa bóng vừa lâu, tự nhiên
- **Glossy**: Bóng, tươi trẻ
- **Lip tint**: Tự nhiên, lâu, không bám viền

**🔍 Tips chọn:**
- Thử trên môi: Màu trên tay khác trên môi
- Xem dưới ánh sáng tự nhiên: Ánh sáng cửa hàng có thể sai
- Chọn theo sự kiện: Đậm cho tối, nhẹ nhàng cho ngày
- Mix màu: Tạo tone độc đáo của riêng bạn

**⭐ Thương hiệu gợi ý:**
- High-end: MAC, Dior, YSL
- Mid-range: 3CE, Romand, Innisfree
- Budget: Maybelline, L'Oreal

Một thỏi son đúng màu sẽ nâng tông toàn bộ khuôn mặt! 💋""",
        "category": "beauty",
        "icon": "💄",
        "priority": 8
    },
    
    # Home Tips
    {
        "title": "10 Mẹo Decor Nhà Nhỏ Đẹp Như Showroom",
        "content": """Nhà nhỏ không có nghĩa là phải chật chội. Với những mẹo decor này, không gian sẽ rộng rãi hơn:

**1. Màu sắc sáng:**
- Tường trắng, kem: Phản chiếu ánh sáng, tạo cảm giác rộng
- Màu nhạt: Pastel, xanh mint, hồng nhạt

**2. Gương:**
- Gương lớn: Tạo chiều sâu, phản chiếu ánh sáng
- Đặt đối diện cửa sổ: Tăng ánh sáng tự nhiên

**3. Nội thất đa năng:**
- Giường có ngăn kéo: Tích trữ đồ
- Bàn gấp: Tiết kiệm không gian
- Kệ treo tường: Không chiếm diện tích sàn

**4. Đồ nội thất nhẹ nhàng:**
- Chân nhỏ: Dễ nhìn xuyên qua
- Trong suốt: Bàn kính, ghế acrylic
- Màu trung tính: Dễ phối, không áp đảo

**5. Tận dụng chiều cao:**
- Kệ cao đến trần: Lưu trữ tối đa
- Treo đồ lên tường: Không bỏ phí không gian

**6. Ánh sáng nhiều lớp:**
- Đèn chính: Trần nhà
- Đèn phụ: Bàn, sàn
- Đèn trang trí: Tạo điểm nhấn

**7. Rèm cửa:**
- Rèm mỏng, sáng: Cho ánh sáng vào
- Đặt cao hơn cửa: Tạo cảm giác cửa cao

**8. Thảm lớn:**
- Thảm lớn hơn đồ nội thất: Tạo cảm giác không gian lớn
- Màu sáng hoặc trung tính

**9. Đồ trang trí tối giản:**
- Ít đồ nhưng chất lượng
- Để trống một số khu vực: Tạo không khí thoáng đãng

**10. Cây xanh:**
- Cây cao: Tạo điểm nhấn dọc
- Cây nhỏ: Bàn, kệ
- Cây treo: Không chiếm diện tích

Với 10 mẹo này, nhà nhỏ của bạn sẽ trở nên sang trọng và rộng rãi! 🏠✨""",
        "category": "home",
        "icon": "🏠",
        "priority": 9
    },
    
    # Guides
    {
        "title": "Bí Kíp Mua Sắm Online An Toàn & Tiết Kiệm",
        "content": """Mua sắm online tiện lợi nhưng cần cẩn thận. Đây là checklist đầy đủ:

**🔒 An toàn:**
- Chọn sàn thương mại điện tử uy tín: Shopee, Tiki, Lazada, Sendo
- Kiểm tra shop rating: 4.5+ sao, nhiều đánh giá
- Đọc review thật: Xem ảnh thật từ khách hàng
- Chat với shop: Hỏi rõ về sản phẩm, chính sách đổi trả
- Chọn phương thức thanh toán an toàn: COD, ví điện tử

**💰 Tiết kiệm:**
- Săn sale: 11/11, 12/12, Black Friday, Flash sale
- Dùng mã giảm giá: Voucher, coupon, coins
- So sánh giá: Xem nhiều shop, nhiều sàn
- Mua combo: Rẻ hơn mua lẻ
- Tích điểm: Đổi voucher cho lần sau

**✅ Kiểm tra sản phẩm:**
- Đọc kỹ mô tả: Kích thước, chất liệu, xuất xứ
- Xem video review: Đánh giá chi tiết
- Kiểm tra ảnh: Xem nhiều góc, nhiều màu
- Hỏi shop về hàng: Chính hãng? Hàng tồn kho?

**📦 Nhận hàng:**
- Quay video khi mở: Bảo vệ quyền lợi
- Kiểm tra ngay: Đúng hàng, đúng số lượng, không hỏng
- Test chức năng: Điện tử, điện máy cần test kỹ

**🔄 Đổi trả:**
- Đọc chính sách: Thời gian đổi trả, điều kiện
- Giữ nguyên hộp: Dễ đổi trả hơn
- Liên hệ shop sớm: Trong vòng 7 ngày

**⭐ Mẹo hay:**
- Follow shop yêu thích: Nhận thông báo sale
- Đặt lịch nhắc nhở: Nhớ sale lớn
- Dùng app: Nhiều ưu đãi hơn web
- Tích điểm thẻ: Nhiều lợi ích

Mua sắm online thông minh = Tiết kiệm + An toàn! 🛒✨""",
        "category": "guides",
        "icon": "🛒",
        "priority": 10
    },
    {
        "title": "Hướng Dẫn Đọc Review & Chọn Sản Phẩm Tốt",
        "content": """Review là nguồn thông tin quý giá, nhưng cần biết cách đọc đúng:

**📖 Đọc review hiệu quả:**
- Đọc nhiều review: Ít nhất 20-30 review
- Xem cả tích cực và tiêu cực: Cân bằng quan điểm
- Review có ảnh/video: Chân thực hơn
- Review từ người dùng thật: Tránh review fake
- Xem theo thời gian: Review mới nhất quan trọng hơn

**🔍 Phân tích review:**
- Tìm điểm chung: Nhiều người nói gì?
- Xem vấn đề lặp lại: Lỗi thường gặp?
- Review chi tiết: Dài, có phân tích = đáng tin
- Review một dòng: Có thể fake, bỏ qua

**⚠️ Nhận diện review fake:**
- Tất cả 5 sao, không có chi tiết
- Review giống nhau: Copy-paste
- Tài khoản mới: Chỉ có 1-2 review
- Ngôn ngữ không tự nhiên: Dịch máy

**✅ Review chất lượng:**
- Có ảnh/video sản phẩm thật
- Kể chi tiết trải nghiệm
- So sánh với sản phẩm khác
- Điểm mạnh và điểm yếu rõ ràng
- Review từ người dùng lâu năm

**🎯 Câu hỏi cần trả lời:**
- Sản phẩm có đúng như mô tả?
- Chất lượng có tốt không?
- Có lỗi gì thường gặp?
- Có đáng giá tiền không?
- Mình có phù hợp không?

**💡 Tips:**
- Đọc review trên nhiều nguồn: Shopee, Tiki, forum
- Hỏi người quen: Người đã dùng thật
- Xem video review: YouTube, TikTok
- Tham gia group: Hỏi cộng đồng

Đọc review đúng cách = Chọn được sản phẩm phù hợp! ⭐""",
        "category": "guides",
        "icon": "⭐",
        "priority": 9
    }
]

# Professional knowledge articles
KNOWLEDGE_ARTICLES = [
    {
        "title": "Review Chi Tiết iPhone 15 Pro Max: Có Đáng Mua Không?",
        "summary": "Đánh giá toàn diện về iPhone 15 Pro Max - chiếc flagship mới nhất của Apple với nhiều cải tiến về camera, hiệu năng và thiết kế.",
        "content": """# Review Chi Tiết iPhone 15 Pro Max 2024

iPhone 15 Pro Max là flagship mới nhất của Apple, mang đến nhiều cải tiến đáng kể so với thế hệ trước. Bài review này sẽ giúp bạn quyết định có nên mua không.

## 📱 Thiết Kế & Chất Lượng

**Vật liệu mới:**
- Titanium nhẹ hơn 19g so với thép không gỉ
- Màu sắc: Titanium tự nhiên, xanh Titanium, trắng Titanium, đen Titanium
- Kích thước: 159.9 x 76.7 x 8.25mm, nặng 221g

**Cải tiến:**
- Cổng USB-C thay vì Lightning (theo quy định EU)
- Nút Action mới: Có thể lập trình các chức năng
- Viền mỏng hơn: Màn hình tràn viền đẹp mắt

## 🎥 Camera - Điểm Nhấn Lớn Nhất

**Camera chính 48MP:**
- Sensor lớn hơn, thu sáng tốt hơn
- Telephoto 5x zoom: Chụp xa chất lượng cao
- Ultra-wide 12MP: Góc rộng hơn, ít méo

**Tính năng camera:**
- Photographic Styles: Tùy chỉnh màu sắc
- ProRAW: Chỉnh sửa chuyên nghiệp
- Action Mode: Video ổn định khi di chuyển
- Cinematic Mode: 4K HDR

**Kết quả thực tế:**
✅ Ảnh sáng tốt: Màu sắc tự nhiên, chi tiết rõ
✅ Ảnh tối: Night mode cải thiện đáng kể
✅ Video: Mượt mà, ổn định, chất lượng cao
⚠️ Zoom 5x: Tốt nhưng chưa bằng S23 Ultra

## ⚡ Hiệu Năng

**Chip A17 Pro:**
- 3nm, nhanh hơn 10-20% so với A16
- GPU mới: Hỗ trợ ray-tracing
- AI nhanh hơn: Xử lý hình ảnh, video tốt hơn

**Thực tế sử dụng:**
- Đa nhiệm mượt mà
- Game nặng chạy tốt, không lag
- Pin dùng cả ngày (xem video, lướt web, chụp ảnh)

## 🔋 Pin & Sạc

**Dung lượng:**
- Pin lớn hơn thế hệ trước
- Dùng cả ngày: Từ 7h sáng đến 11h tối còn 20-30%
- Gaming: 4-5 giờ liên tục

**Sạc:**
- USB-C: Sạc nhanh hơn (tối đa 27W)
- Wireless: MagSafe, Qi
- Thời gian sạc: 0-50% trong 30 phút

## 💰 Giá & Đánh Giá Tổng Thể

**Giá thị trường:**
- Chính hãng: 32.999.000 - 37.999.000 VNĐ
- Xách tay: Rẻ hơn 3-5 triệu
- Cũ: Giảm 15-20%

**Ai nên mua:**
✅ Người dùng iOS trung thành
✅ Yêu thích chụp ảnh, quay video
✅ Cần hiệu năng cao
✅ Muốn flagship tốt nhất

**Ai không nên:**
❌ Ngân sách hạn chế
❌ Không cần camera quá tốt
❌ Đã dùng iPhone 14 Pro Max (không cần nâng cấp ngay)

## ⭐ Kết Luận

iPhone 15 Pro Max là chiếc smartphone tốt nhất hiện tại của Apple với camera xuất sắc, hiệu năng mạnh mẽ và thiết kế sang trọng. Tuy nhiên, giá khá cao và không có thay đổi cách mạng so với thế hệ trước.

**Điểm: 9/10**

**Nên mua nếu:** Bạn đang dùng iPhone cũ (12 trở xuống) hoặc muốn camera tốt nhất
**Có thể đợi:** Nếu đang dùng iPhone 13-14 series

---

*Review dựa trên trải nghiệm thực tế 2 tuần sử dụng. Giá và thông tin có thể thay đổi theo thời gian.*""",
        "category": "electronics",
        "article_type": "review",
        "author": "Tech Expert",
        "tags": "iphone, smartphone, review, camera, hiệu năng",
        "image_url": "https://images.unsplash.com/photo-1592899677977-9c10ca588bbd?w=800",
        "is_featured": True,
        "published_at": datetime.now() - timedelta(days=5)
    },
    {
        "title": "Case Study: Từ Zero Đến Hero - Xây Dựng Tủ Đồ Tối Giản",
        "summary": "Câu chuyện thực tế về hành trình xây dựng tủ đồ tối giản chất lượng, từ người có tủ đầy quần áo đến tủ đồ gọn gàng với 20 items nhưng mix được trăm outfits.",
        "content": """# Case Study: Từ Zero Đến Hero - Xây Dựng Tủ Đồ Tối Giản

## 🎯 Mục Tiêu Ban Đầu

**Tình huống:**
- Tủ đồ quá đầy: Hơn 100 items nhưng vẫn "không có gì để mặc"
- Chi phí cao: Mua nhiều nhưng không dùng
- Lộn xộn: Khó tìm đồ, tốn thời gian chọn đồ

**Mục tiêu:**
- Giảm còn 20-30 items chất lượng
- Tiết kiệm 50% chi phí mua sắm
- Dễ dàng mix & match

## 📊 Quy Trình Thực Hiện

### Bước 1: Phân Loại & Đánh Giá (1 tuần)

**Công việc:**
1. Lấy tất cả quần áo ra ngoài
2. Phân loại: Đang dùng / Không dùng / Cần sửa
3. Đánh giá mỗi item:
   - Mặc bao nhiêu lần trong 6 tháng?
   - Còn vừa không?
   - Còn thích không?
   - Có item tương tự không?

**Kết quả:**
- Giữ lại: 25 items
- Bán/Cho: 60 items
- Vứt: 15 items (hỏng, không dùng được)

### Bước 2: Xác Định Phong Cách (1 tuần)

**Câu hỏi:**
- Bạn muốn trông như thế nào?
- Công việc yêu cầu gì?
- Phong cách sống ra sao?

**Kết quả:**
- Phong cách: Minimalist, công sở-casual
- Màu sắc chủ đạo: Trắng, đen, be, xanh navy
- Chất liệu ưu tiên: Cotton, linen, lụa

### Bước 3: Lập Danh Sách Mua Sắm (2 tuần)

**Nguyên tắc:**
- Chỉ mua item cần thiết
- Ưu tiên chất lượng > số lượng
- Đa năng: Mix được nhiều outfit

**Danh sách 20 items:**

**Áo (8 items):**
1. Áo sơ mi trắng (2 cái)
2. Áo thun trắng, đen (3 cái)
3. Áo len dài tay (2 cái)
4. Áo khoác blazer xanh navy

**Quần (5 items):**
1. Quần jean xanh đậm (2 cái)
2. Quần âu đen (1 cái)
3. Quần short kaki (2 cái)

**Váy/Đầm (3 items):**
1. Váy midi đen
2. Đầm sơ mi trắng
3. Váy chữ A be

**Áo khoác (2 items):**
1. Áo khoác dạ
2. Áo khoác gió

**Giày (2 items):**
1. Giày sneaker trắng
2. Giày cao gót đen

### Bước 4: Mua Sắm Thông Minh (1 tháng)

**Chiến lược:**
- Mua từng món, không vội
- Chờ sale: Black Friday, Tết
- So sánh giá nhiều nơi
- Ưu tiên thương hiệu uy tín

**Ngân sách:**
- Trước: 15 triệu/năm (mua nhiều, chất lượng thấp)
- Sau: 8 triệu/năm (mua ít, chất lượng cao)

### Bước 5: Mix & Match

**Nguyên tắc:**
- Base neutral + accent color
- Layer để tạo chiều sâu
- Phụ kiện thay đổi look

**Ví dụ outfits:**
- Công sở: Sơ mi trắng + Quần âu đen + Blazer
- Casual: Thun trắng + Jeans + Sneaker
- Đi chơi: Đầm sơ mi + Giày cao gót

## 📈 Kết Quả Sau 6 Tháng

**Thành công:**
✅ Tủ đồ gọn gàng: Từ 100 → 45 items
✅ Tiết kiệm thời gian: Chọn đồ 5 phút thay vì 30 phút
✅ Tiết kiệm tiền: Giảm 50% chi phí mua sắm
✅ Tự tin hơn: Luôn có đồ đẹp để mặc
✅ Bền hơn: Đồ chất lượng dùng lâu

**Số liệu:**
- Số lần mua sắm: 12 → 4 lần/năm
- Chi phí/năm: 15 triệu → 8 triệu VNĐ
- Thời gian chọn đồ: 30 phút → 5 phút/ngày
- Satisfaction: 6/10 → 9/10

## 💡 Bài Học Kinh Nghiệm

**Những gì làm đúng:**
1. Kiên nhẫn: Không vội mua tất cả cùng lúc
2. Chất lượng > Số lượng: Đồ tốt dùng lâu hơn
3. Neutral base: Dễ mix hơn màu sắc nổi

**Những gì cần cải thiện:**
1. Nên có checklist trước khi mua
2. Nên thử đồ tại cửa hàng kỹ hơn
3. Nên có một số items màu sắc (tránh quá đơn điệu)

## 🎯 Khuyến Nghị

**Cho người mới bắt đầu:**
- Bắt đầu từ từ: Giảm 20% mỗi tháng
- Xác định phong cách trước
- Mua đồ chất lượng, không vội

**Mục tiêu dài hạn:**
- Duy trì 30-40 items
- Chỉ mua khi thật sự cần
- Bán/Cho đồ không dùng

---

*Case study dựa trên trải nghiệm thực tế của một người trong 6 tháng. Kết quả có thể khác nhau tùy vào tình huống cá nhân.*""",
        "category": "fashion",
        "article_type": "case-study",
        "author": "Fashion Consultant",
        "tags": "tủ đồ tối giản, phong cách, case study, thời trang",
        "image_url": "https://images.unsplash.com/photo-1445205170230-053b83016050?w=800",
        "is_featured": True,
        "published_at": datetime.now() - timedelta(days=10)
    },
    {
        "title": "Hướng Dẫn Toàn Diện: Chọn Mỹ Phẩm Cho Da Nhạy Cảm",
        "summary": "Guide chi tiết về cách chọn và sử dụng mỹ phẩm cho làn da nhạy cảm, tránh kích ứng và đạt hiệu quả chăm sóc da tốt nhất.",
        "content": """# Hướng Dẫn Toàn Diện: Chọn Mỹ Phẩm Cho Da Nhạy Cảm

Da nhạy cảm cần được chăm sóc đặc biệt. Guide này sẽ giúp bạn chọn đúng sản phẩm và tránh kích ứng.

## 🧪 Hiểu Về Da Nhạy Cảm

**Dấu hiệu da nhạy cảm:**
- Dễ đỏ, ngứa khi thời tiết thay đổi
- Phản ứng với sản phẩm mới
- Cảm giác căng, khô sau rửa mặt
- Dễ nổi mụn, mẩn đỏ

**Nguyên nhân:**
- Hàng rào da yếu
- Thiếu ẩm
- Tiếp xúc với hóa chất mạnh
- Di truyền

## ✅ Nguyên Tắc Chọn Sản Phẩm

### 1. Thành Phần Cần Tránh

**Kích ứng cao:**
- ❌ Alcohol (ethanol, denatured alcohol)
- ❌ Fragrance/Parfum: Hương liệu nhân tạo
- ❌ Essential oils: Tinh dầu (có thể gây kích ứng)
- ❌ Sulfates: SLS, SLES (tạo bọt mạnh)
- ❌ Retinoids mạnh: Retinol, Tretinoin (cần thận trọng)
- ❌ AHA/BHA nồng độ cao: Làm mỏng da

### 2. Thành Phần Nên Dùng

**An toàn & Dịu nhẹ:**
- ✅ Niacinamide: Chống viêm, làm dịu
- ✅ Ceramides: Phục hồi hàng rào da
- ✅ Hyaluronic Acid: Giữ ẩm nhẹ nhàng
- ✅ Glycerin: Dưỡng ẩm tự nhiên
- ✅ Centella Asiatica: Làm dịu, chống viêm
- ✅ Panthenol (Vitamin B5): Phục hồi da
- ✅ Allantoin: Làm dịu, giảm kích ứng

### 3. Cách Đọc Thành Phần

**Bảng thành phần (INCI):**
- Thành phần đầu: Nồng độ cao (5-10%+)
- Thành phần cuối: Nồng độ thấp (<1%)
- Tìm "Fragrance-free": Không hương liệu
- Tìm "Hypoallergenic": Ít gây dị ứng

## 🛍️ Sản Phẩm Gợi Ý

### Sữa Rửa Mặt

**Tiêu chí:**
- pH 5.5 (gần với pH da)
- Không tạo bọt mạnh
- Dạng gel, sữa nhẹ

**Gợi ý:**
- La Roche-Posay Toleriane
- Cetaphil Gentle Cleanser
- Aveeno Calm + Restore

### Toner

**Tiêu chí:**
- Không cồn
- Có thành phần làm dịu
- Cân bằng pH

**Gợi ý:**
- Klairs Supple Preparation Toner
- COSRX Centella Water
- Innisfree Green Tea Balancing Toner

### Serum

**Tiêu chí:**
- Niacinamide, Centella
- Không retinol mạnh
- Nồng độ thấp khi bắt đầu

**Gợi ý:**
- The Ordinary Niacinamide 10%
- Dr.Jart+ Cicapair Serum
- Some By Mi Propolis Serum

### Kem Dưỡng Ẩm

**Tiêu chí:**
- Ceramides, Hyaluronic Acid
- Không hương liệu
- Kết cấu mỏng, dễ thấm

**Gợi ý:**
- CeraVe Moisturizing Cream
- La Roche-Posay Cicaplast
- Klairs Rich Moist Soothing Cream

### Kem Chống Nắng

**Tiêu chí:**
- Mineral (Zinc, Titanium)
- SPF 30-50
- Không cồn, không hương

**Gợi ý:**
- EltaMD UV Clear
- COSRX Aloe Soothing Sun Cream
- La Roche-Posay Anthelios

## 🔬 Quy Trình Test Sản Phẩm

**Patch test:**
1. Rửa sạch vùng da test (sau tai, cổ tay)
2. Bôi sản phẩm lên vùng nhỏ
3. Đợi 24-48 giờ
4. Kiểm tra: Đỏ, ngứa, mẩn?
5. Nếu OK: Thử lên mặt với lượng ít

**Giới thiệu từ từ:**
- Tuần 1: Dùng 1 lần/tuần
- Tuần 2: Dùng 2-3 lần/tuần
- Tuần 3: Dùng hàng ngày nếu không có phản ứng

## ⚠️ Lưu Ý Quan Trọng

**Khi da bị kích ứng:**
1. Ngưng sản phẩm ngay
2. Rửa mặt bằng nước sạch
3. Dùng kem dưỡng dịu nhẹ
4. Tránh makeup, sản phẩm mới
5. Nếu nặng: Đi khám da liễu

**Nguyên tắc "Less is more":**
- Đơn giản hóa routine
- Không dùng quá nhiều sản phẩm
- Tập trung vào làm dịu và dưỡng ẩm

## 💡 Tips Bổ Sung

**Lối sống:**
- Uống đủ nước: 2-2.5 lít/ngày
- Ngủ đủ: 7-8 giờ/đêm
- Tránh stress: Ảnh hưởng đến da
- Chế độ ăn: Tránh đồ cay, nóng

**Môi trường:**
- Tránh ánh nắng trực tiếp
- Độ ẩm phòng: 40-60%
- Không rửa mặt bằng nước quá nóng
- Thay khăn mặt thường xuyên

## 📝 Checklist Mua Sắm

Trước khi mua, kiểm tra:
- [ ] Fragrance-free / Không hương liệu
- [ ] Hypoallergenic / Ít gây dị ứng
- [ ] Phù hợp da nhạy cảm
- [ ] Thành phần an toàn (kiểm tra INCI)
- [ ] Có thể test trước (sample, patch test)
- [ ] Chính sách đổi trả (nếu không hợp)

---

*Guide này dựa trên nghiên cứu và kinh nghiệm. Luôn tham khảo ý kiến bác sĩ da liễu nếu có vấn đề nghiêm trọng.*""",
        "category": "beauty",
        "article_type": "guide",
        "author": "Dermatology Expert",
        "tags": "da nhạy cảm, mỹ phẩm, skincare, hướng dẫn",
        "image_url": "https://images.unsplash.com/photo-1612817288484-6f916006741a?w=800",
        "is_featured": False,
        "published_at": datetime.now() - timedelta(days=3)
    }
]

def seed_shopping_tips(db):
    """Seed shopping tips"""
    logger.info("Seeding shopping tips...")
    
    # Check if tips already exist
    existing_count = db.query(func.count(ShoppingTip.id)).scalar() or 0
    if existing_count > 0:
        logger.info(f"Found {existing_count} existing tips. Adding new tips...")
    
    # Get admin user for created_by (optional)
    admin_user = db.query(User).filter(User.email.like('%admin%')).first()
    admin_id = admin_user.id if admin_user else None
    
    from sqlalchemy import text
    
    added_count = 0
    for tip_data in SHOPPING_TIPS:
        # Check if tip already exists using raw SQL
        check_query = text("SELECT COUNT(*) FROM shopping_tips WHERE title = :title")
        result = db.execute(check_query, {"title": tip_data["title"]})
        exists = result.scalar() > 0
        
        if not exists:
            # Insert using raw SQL to avoid ORM mapping issues
            insert_query = text("""
                INSERT INTO shopping_tips (title, content, category, icon, priority, view_count, is_active, created_by, created_at, updated_at)
                VALUES (:title, :content, :category, :icon, :priority, :view_count, :is_active, :created_by, GETDATE(), GETDATE())
            """)
            
            try:
                db.execute(insert_query, {
                    "title": tip_data["title"],
                    "content": tip_data["content"],
                    "category": tip_data["category"],
                    "icon": tip_data.get("icon", "💡"),
                    "priority": tip_data.get("priority", 5),
                    "view_count": 0,
                    "is_active": 1,
                    "created_by": admin_id
                })
                added_count += 1
                logger.info(f"Added tip: {tip_data['title'][:50]}...")
            except Exception as e:
                logger.error(f"Error adding tip '{tip_data['title'][:50]}...': {e}")
        else:
            logger.info(f"Tip already exists: {tip_data['title'][:50]}...")
    
    db.commit()
    logger.info(f"✓ Added {added_count} shopping tips")

def seed_knowledge_articles(db):
    """Seed knowledge articles"""
    logger.info("Seeding knowledge articles...")
    
    # Check if articles already exist
    existing_count = db.query(func.count(KnowledgeArticle.id)).scalar() or 0
    if existing_count > 0:
        logger.info(f"Found {existing_count} existing articles. Adding new articles...")
    
    # Get admin user for created_by (optional)
    admin_user = db.query(User).filter(User.email.like('%admin%')).first()
    admin_id = admin_user.id if admin_user else None
    
    from sqlalchemy import text
    
    added_count = 0
    for article_data in KNOWLEDGE_ARTICLES:
        # Check if article already exists using raw SQL
        check_query = text("SELECT COUNT(*) FROM knowledge_articles WHERE title = :title")
        result = db.execute(check_query, {"title": article_data["title"]})
        exists = result.scalar() > 0
        
        if not exists:
            # Insert using raw SQL to avoid ORM mapping issues
            published_at = article_data.get("published_at", datetime.now())
            
            insert_query = text("""
                INSERT INTO knowledge_articles (
                    title, summary, content, category, article_type, image_url, 
                    author, tags, view_count, like_count, is_featured, is_active, 
                    published_at, created_by, created_at, updated_at
                )
                VALUES (
                    :title, :summary, :content, :category, :article_type, :image_url,
                    :author, :tags, :view_count, :like_count, :is_featured, :is_active,
                    :published_at, :created_by, GETDATE(), GETDATE()
                )
            """)
            
            try:
                db.execute(insert_query, {
                    "title": article_data["title"],
                    "summary": article_data.get("summary", ""),
                    "content": article_data["content"],
                    "category": article_data["category"],
                    "article_type": article_data.get("article_type", "guide"),
                    "image_url": article_data.get("image_url"),
                    "author": article_data.get("author"),
                    "tags": article_data.get("tags"),
                    "view_count": random.randint(50, 500),
                    "like_count": random.randint(10, 100),
                    "is_featured": 1 if article_data.get("is_featured", False) else 0,
                    "is_active": 1,
                    "published_at": published_at,
                    "created_by": admin_id
                })
                added_count += 1
                logger.info(f"Added article: {article_data['title'][:50]}...")
            except Exception as e:
                logger.error(f"Error adding article '{article_data['title'][:50]}...': {e}")
        else:
            logger.info(f"Article already exists: {article_data['title'][:50]}...")
    
    db.commit()
    logger.info(f"✓ Added {added_count} knowledge articles")

def main():
    """Main function"""
    logger.info("=" * 70)
    logger.info("🌱 SEEDING SHOPPING SUPPORT DATA 🌱")
    logger.info("Professional, engaging content for customers")
    logger.info("=" * 70)
    
    db = SessionLocal()
    try:
        # Seed shopping tips
        seed_shopping_tips(db)
        
        # Seed knowledge articles
        seed_knowledge_articles(db)
        
        # Summary
        tips_count = db.query(func.count(ShoppingTip.id)).scalar() or 0
        articles_count = db.query(func.count(KnowledgeArticle.id)).scalar() or 0
        
        logger.info("=" * 70)
        logger.info("✓ SEEDING COMPLETED!")
        logger.info(f"Total Shopping Tips: {tips_count}")
        logger.info(f"Total Knowledge Articles: {articles_count}")
        logger.info("=" * 70)
        logger.info("\n🎉 Your Shopping Support is now ready with professional content!")
        logger.info("Users can now browse tips and articles on the frontend.")
        
    except Exception as e:
        logger.exception(f"Error seeding data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()

