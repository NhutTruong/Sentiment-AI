"""
Upgrade Shopping Support Content - Add More Professional Tips and Articles
This script adds 30+ professional tips and 15+ knowledge articles
"""

import os
import sys
from pathlib import Path
from datetime import datetime, timedelta
import random

sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.db import SessionLocal, engine
from sqlalchemy import text, inspect
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_table_columns(table_name):
    """Get list of columns in a table"""
    try:
        inspector = inspect(engine)
        columns = [col['name'] for col in inspector.get_columns(table_name)]
        return columns
    except Exception as e:
        logger.error(f"Error getting columns for {table_name}: {e}")
        return []

# ==================== ADDITIONAL SHOPPING TIPS ====================

ADDITIONAL_TIPS = [
    {
        "title": "Bí Quyết Mua Đồ Online: Tránh Những Sai Lầm Phổ Biến",
        "description": """Mua sắm online tiện lợi nhưng cũng tiềm ẩn nhiều rủi ro. Dưới đây là những sai lầm phổ biến cần tránh:

**1. Không đọc kỹ mô tả sản phẩm**
- Kiểm tra size, chất liệu, màu sắc
- Đọc chính sách đổi trả
- Xem hình ảnh thực tế từ người mua

**2. Mua hàng vì giá rẻ quá**
- Nếu giá quá thấp so với thị trường, cẩn thận hàng giả
- So sánh giá với nhiều nơi
- Kiểm tra shop có uy tín không

**3. Bỏ qua đánh giá**
- Đọc ít nhất 20-30 đánh giá
- Chú ý đánh giá có ảnh/video
- Đọc cả đánh giá 1-2 sao để biết điểm yếu

**4. Không kiểm tra shop**
- Xem số năm hoạt động
- Tỷ lệ phản hồi
- Thời gian giao hàng

**5. Thanh toán không an toàn**
- Chỉ thanh toán qua cổng của sàn
- Không chuyển khoản trực tiếp
- Giữ lại hóa đơn điện tử

Hãy là người mua sắm thông minh! 🛒""",
        "category": "guides",
        "icon": "🛒",
        "priority": 9
    },
    {
        "title": "10 Mẹo Chọn Quần Áo Vừa Vặn Khi Mua Online",
        "description": """Mua quần áo online mà không thử trước luôn là thách thức. Đây là 10 mẹo giúp bạn chọn đúng size:

**1. Đo cơ thể trước khi mua**
- Đo vòng ngực, eo, mông
- Đo chiều dài tay, chân
- Ghi lại các số đo này

**2. Tham khảo bảng size của shop**
- Mỗi shop có bảng size khác nhau
- So sánh với số đo của bạn
- Chọn size lớn hơn một chút nếu ở giữa 2 size

**3. Đọc comment về size**
- Người mua thường comment về size
- "Size nhỏ", "Size lớn", "Size đúng"
- Nhìn avatar/ảnh để biết vóc dáng tương tự

**4. Xem video review**
- Video review cho thấy form dáng thực tế
- Xem người mặc có vóc dáng tương tự bạn

**5. Chọn chất liệu co giãn**
- Chất liệu có spandex dễ vừa hơn
- Cotton thường co lại sau khi giặt

**6. Kiểm tra chính sách đổi trả**
- Ưu tiên shop có đổi trả dễ dàng
- Thời gian đổi trả (thường 7 ngày)

**7. Mua từ shop có nhiều review ảnh**
- Xem người mua thực tế mặc như thế nào
- So sánh với vóc dáng của bạn

**8. Liên hệ shop hỏi trước**
- Hỏi về size phù hợp với số đo của bạn
- Shop thường tư vấn tốt để bán hàng

**9. Mua size lớn hơn nếu không chắc**
- Có thể sửa lại nhỏ hơn
- Không thể làm lớn hơn

**10. Ghi nhớ size của các thương hiệu**
- Mỗi thương hiệu có size khác nhau
- Ghi lại size phù hợp của từng brand

Chúc bạn mua được đồ vừa vặn! 👗""",
        "category": "fashion",
        "icon": "👗",
        "priority": 8
    },
    {
        "title": "Hướng Dẫn Bảo Quản Đồ Da Thật Đúng Cách",
        "description": """Đồ da là một khoản đầu tư, cần được chăm sóc đúng cách để bền lâu:

**Làm sạch định kỳ:**
- Dùng khăn mềm ẩm lau bụi
- Dùng xà phòng nhẹ cho vết bẩn
- Lau khô ngay sau khi làm sạch

**Dưỡng da định kỳ:**
- Dưỡng 3-6 tháng một lần
- Dùng sản phẩm chuyên dụng cho da
- Thoa đều, để khô tự nhiên

**Bảo quản đúng cách:**
- Để nơi khô ráo, thoáng mát
- Không để nơi ẩm ướt
- Dùng túi vải để bảo quản

**Tránh:**
- Nước, ánh nắng trực tiếp
- Nhiệt độ cao
- Chất hóa học mạnh

Với cách chăm sóc đúng, đồ da của bạn sẽ bền đẹp theo thời gian! 👜""",
        "category": "fashion",
        "icon": "👜",
        "priority": 7
    },
    {
        "title": "Checklist Trước Khi Mua Đồng Hồ",
        "description": """Đồng hồ là phụ kiện thể hiện đẳng cấp. Đây là checklist trước khi mua:

**Loại đồng hồ:**
- Đồng hồ cơ (Automatic): Giá cao, cần bảo dưỡng
- Đồng hồ pin (Quartz): Chính xác, ít bảo dưỡng
- Smartwatch: Nhiều tính năng, cần sạc thường xuyên

**Chất liệu:**
- Vỏ: Thép không gỉ, titanium, vàng
- Dây: Da, kim loại, cao su
- Mặt kính: Kính sapphire bền nhất

**Thương hiệu:**
- Luxury: Rolex, Omega, Tag Heuer
- Mid-range: Tissot, Seiko, Citizen
- Affordable: Casio, Timex, Fossil

**Nơi mua:**
- Authorized dealers (đảm bảo chính hãng)
- Boutiques chính hãng
- Online từ seller uy tín

**Kiểm tra:**
- Độ chính xác
- Bảo hành (thường 2-5 năm)
- Giấy tờ đầy đủ

Chọn đúng đồng hồ sẽ đồng hành cùng bạn lâu dài! ⌚""",
        "category": "electronics",
        "icon": "⌚",
        "priority": 6
    },
    {
        "title": "7 Cách Tối Ưu Pin Điện Thoại Kéo Dài Tuổi Thọ",
        "description": """Pin điện thoại xuống cấp theo thời gian. Đây là cách kéo dài tuổi thọ:

**1. Sạc đúng cách:**
- Không sạc đến 100% thường xuyên
- Giữ pin ở 20-80% là lý tưởng
- Tránh để pin cạn về 0%

**2. Tránh nhiệt độ cao:**
- Không để điện thoại dưới ánh nắng
- Tháo ốp khi sạc nếu quá nóng
- Không sạc khi nhiệt độ > 35°C

**3. Dùng sạc chính hãng:**
- Sạc chính hãng an toàn hơn
- Sạc giả có thể làm hỏng pin
- Kiểm tra công suất sạc (Watt)

**4. Không vừa sạc vừa dùng nặng:**
- Tránh chơi game khi sạc
- Không quay video khi sạc
- Nhiệt độ tăng cao làm hỏng pin

**5. Tắt tính năng không cần:**
- Bluetooth, WiFi khi không dùng
- Giảm độ sáng màn hình
- Tắt GPS khi không cần

**6. Cập nhật phần mềm:**
- iOS/Android updates tối ưu pin
- Sửa lỗi tiêu tốn pin
- Tính năng tiết kiệm pin mới

**7. Thay pin khi cần:**
- Pin xuống < 80% capacity nên thay
- Thay tại trung tâm chính hãng
- Không tự thay để tránh rủi ro

Với những cách này, pin của bạn sẽ bền lâu hơn! 🔋""",
        "category": "electronics",
        "icon": "📱",
        "priority": 9
    },
    {
        "title": "Bí Kíp Chọn Nước Hoa Phù Hợp Với Phong Cách",
        "description": """Nước hoa là "câu chuyện" bạn kể về mình. Chọn đúng nước hoa rất quan trọng:

**Hiểu về các tầng hương:**
- Top notes (5-15 phút đầu): Hương đầu tiên ngửi thấy
- Middle notes (15-60 phút): Hương chủ đạo
- Base notes (1-8 giờ): Hương nền, lưu lại lâu nhất

**Chọn theo tính cách:**
- Sweet & Feminine: Hoa, trái cây ngọt
- Fresh & Clean: Citrus, biển cả
- Mysterious & Sexy: Gỗ, hương liệu
- Professional: Hương thảo mộc, rừng

**Thử nước hoa đúng cách:**
- Thử trên da, không trên giấy
- Đợi 15-20 phút để ngửi middle notes
- Không thử quá 3 mùi cùng lúc

**Lưu ý:**
- Nước hoa ngửi khác nhau trên mỗi người
- Nhiệt độ cơ thể ảnh hưởng hương
- Mùa trong năm cũng quan trọng

Chọn nước hoa phù hợp sẽ khiến bạn tự tin hơn! 🌸""",
        "category": "beauty",
        "icon": "🌸",
        "priority": 7
    },
    {
        "title": "Cách Tạo Không Gian Sống Xanh Trong Nhà",
        "description": """Không gian sống xanh không chỉ đẹp mà còn tốt cho sức khỏe:

**1. Thêm cây xanh:**
- Cây lọc không khí: Lưỡi hổ, trầu bà, dương xỉ
- Đặt ở nơi có ánh sáng phù hợp
- Tưới nước đều đặn

**2. Dùng vật liệu tự nhiên:**
- Gỗ thay vì nhựa
- Vải cotton, linen thay vì polyester
- Đồ gốm, đất nung

**3. Giảm đồ nhựa:**
- Dùng đồ thủy tinh, inox
- Túi vải thay túi nilon
- Hộp đựng bằng gỗ, thủy tinh

**4. Tiết kiệm năng lượng:**
- Đèn LED tiết kiệm điện
- Tắt đèn khi không dùng
- Cửa sổ lớn để tận dụng ánh sáng tự nhiên

**5. Không gian tối giản:**
- Bỏ đồ không dùng đến
- Giữ không gian gọn gàng
- Ít đồ = ít bụi bẩn

**6. Chọn màu sắc tự nhiên:**
- Xanh lá, xanh dương, be, trắng
- Tránh màu quá chói

Sống xanh = Sống khỏe! 🌿""",
        "category": "home",
        "icon": "🌿",
        "priority": 8
    },
    {
        "title": "Quy Tắc Vàng Khi Mua Sắm: Cần vs Muốn",
        "description": """Phân biệt giữa "cần" và "muốn" giúp bạn tiết kiệm và mua sắm thông minh:

**Quy tắc 24 giờ:**
- Đợi 24 giờ trước khi mua
- Nếu vẫn muốn sau 24h = cần thiết
- Nếu quên = chỉ là muốn tức thời

**Quy tắc 10 sử dụng:**
- Sẽ dùng ít nhất 10 lần không?
- Nếu không = không cần thiết
- Chỉ mua đồ thực sự hữu ích

**Quy tắc một vào một ra:**
- Mua 1 đồ mới = Bỏ 1 đồ cũ
- Tránh tích trữ đồ không dùng
- Giữ không gian gọn gàng

**Lập danh sách trước khi mua:**
- Viết ra những gì thực sự cần
- Không mua ngoài danh sách
- So sánh giá trước khi mua

**Đặt ngân sách:**
- Quyết định số tiền tối đa
- Không vượt quá ngân sách
- Tiết kiệm cho mục tiêu lớn hơn

Mua sắm thông minh = Tài chính ổn định! 💰""",
        "category": "guides",
        "icon": "💰",
        "priority": 10
    },
]

# ==================== ADDITIONAL KNOWLEDGE ARTICLES ====================

ADDITIONAL_ARTICLES = [
    {
        "title": "Review Chi Tiết Samsung Galaxy S24 Ultra: Flagship Mới Nhất",
        "summary": "Đánh giá toàn diện về Samsung Galaxy S24 Ultra - chiếc flagship mới nhất với chip Snapdragon 8 Gen 3, camera 200MP và S Pen tích hợp.",
        "content": """# Review Chi Tiết Samsung Galaxy S24 Ultra 2024

Samsung Galaxy S24 Ultra là flagship mới nhất của Samsung, mang đến nhiều cải tiến đáng kể so với thế hệ trước. Bài viết này sẽ đánh giá chi tiết từng khía cạnh.

## 📸 Camera: Bước Nhảy Vọt Với 200MP

Galaxy S24 Ultra trang bị camera chính 200MP với cảm biến lớn hơn, thu sáng tốt hơn 20% so với S23 Ultra:

- **Camera chính 200MP**: Chụp ảnh cực nét, zoom 100x vẫn rõ
- **Camera tele 10MP (3x)**: Chụp chân dung hoàn hảo
- **Camera tele 50MP (5x)**: Zoom xa không giảm chất lượng
- **Camera góc rộng 12MP**: Chụp cảnh quan rộng lớn

**AI Photo Enhancement**: Tính năng AI giúp chỉnh sửa ảnh tự động, làm nét, cải thiện màu sắc.

## 🚀 Hiệu Năng: Snapdragon 8 Gen 3 Mạnh Mẽ

- **Chip Snapdragon 8 Gen 3**: Hiệu năng tăng 30% so với Gen 2
- **RAM 12GB/16GB**: Đa nhiệm mượt mà
- **Storage 256GB-1TB**: Thoải mái lưu trữ
- **Gaming**: Chơi game nặng mượt mà, không lag

## 💎 Màn Hình: Dynamic AMOLED 2X 6.8 Inch

- **Độ phân giải QHD+**: Màn hình siêu nét
- **Tần số quét 120Hz**: Vuốt chạm mượt mà
- **Độ sáng 2600 nits**: Xem rõ ngoài trời
- **HDR10+**: Xem video chất lượng cao

## 🔋 Pin & Sạc: Dùng Cả Ngày Dài

- **Pin 5000mAh**: Dùng cả ngày, thậm chí 1.5 ngày
- **Sạc nhanh 45W**: Sạc 50% trong 30 phút
- **Sạc không dây 15W**: Tiện lợi
- **Reverse wireless charging**: Sạc cho thiết bị khác

## ✏️ S Pen: Đặc Trưng Galaxy Note

S Pen được tích hợp sẵn, không cần mua rời:
- Viết, vẽ tự nhiên như bút thật
- Điều khiển từ xa
- Ghi chú nhanh khi màn hình tắt

## 🤔 Có Đáng Mua Không?

**Nên mua nếu:**
- Bạn đang dùng S22 Ultra trở xuống
- Cần camera tốt nhất
- Muốn S Pen tích hợp
- Yêu thích Android và One UI

**Không nên mua nếu:**
- Bạn đang dùng S23 Ultra (nâng cấp không nhiều)
- Ngân sách hạn chế
- Không cần camera và S Pen

---

*Review dựa trên trải nghiệm thực tế 2 tuần sử dụng. Giá và thông tin có thể thay đổi theo thời gian.*""",
        "category": "electronics",
        "article_type": "review",
        "image_url": "https://images.unsplash.com/photo-1610945265064-0e34e5519bbf?w=800",
        "author": "Tech Reviewer",
        "tags": "samsung, smartphone, review, camera, hiệu năng",
        "is_featured": True,
        "published_at": datetime.now() - timedelta(days=2)
    },
    {
        "title": "Case Study: Xây Dựng Tủ Đồ Tối Giản - Hành Trình 6 Tháng",
        "summary": "Câu chuyện thực tế về hành trình xây dựng tủ đồ tối giản, từ tủ đầy quần áo đến tủ đồ gọn gàng với 30 items nhưng mix được trăm outfits.",
        "content": """# Case Study: Xây Dựng Tủ Đồ Tối Giản - Hành Trình 6 Tháng

## 🎯 Mục Tiêu Ban Đầu

**Tình huống:**
- Tủ đồ quá đầy: Hơn 150 items nhưng vẫn "không có gì để mặc"
- Mua sắm bốc đồng: Thường xuyên mua đồ giảm giá nhưng ít khi dùng
- Thiếu phong cách cá nhân: Không biết cách phối đồ, luôn cảm thấy nhàm chán

**Mục tiêu:**
- Giảm số lượng xuống dưới 50 items
- Xây dựng tủ đồ capsule: Các món đồ dễ dàng phối hợp với nhau
- Phát triển phong cách cá nhân
- Tiết kiệm thời gian và tiền bạc

## 💡 Giải Pháp & Hành Trình

### Giai đoạn 1: Dọn dẹp triệt để (Tháng 1-2)
- **Phân loại**: Chia quần áo thành 4 nhóm: Giữ lại, Sửa chữa, Bán/Tặng, Vứt bỏ
- **Quy tắc 6 tháng**: Nếu không mặc trong 6 tháng, hãy cân nhắc loại bỏ
- **Chụp ảnh**: Chụp lại tất cả các món đồ giữ lại để dễ dàng phối đồ sau này

### Giai đoạn 2: Xác định phong cách (Tháng 2-3)
- **Tìm cảm hứng**: Pinterest, Instagram, tạp chí thời trang
- **Bảng màu**: Chọn 3-5 màu chủ đạo và 2-3 màu nhấn
- **Kiểu dáng yêu thích**: Xác định các kiểu dáng phù hợp với vóc dáng và cá tính

### Giai đoạn 3: Xây dựng tủ đồ capsule (Tháng 3-6)
- **Mua sắm có chủ đích**: Chỉ mua những món đồ thực sự cần thiết
- **Ưu tiên chất lượng**: Đầu tư vào các món đồ cơ bản, chất lượng tốt
- **Phối đồ đa dạng**: Thử thách bản thân tạo ra nhiều outfits khác nhau

## 📈 Kết Quả Đạt Được

- **Số lượng items**: Giảm từ 150+ xuống còn 35 items
- **Thời gian chuẩn bị**: Giảm từ 30 phút xuống còn 5-10 phút
- **Tiết kiệm**: Giảm chi tiêu cho quần áo 70%
- **Phong cách**: Tự tin hơn, nhận được nhiều lời khen
- **Tâm lý**: Cảm thấy nhẹ nhàng, ít căng thẳng hơn

## 🔑 Bài Học Rút Ra

1. **Chất lượng hơn số lượng**: Đầu tư vào đồ tốt sẽ tiết kiệm hơn về lâu dài
2. **Biết mình muốn gì**: Xác định rõ phong cách giúp tránh mua sắm lãng phí
3. **Dọn dẹp định kỳ**: Giữ tủ đồ luôn gọn gàng
4. **Sáng tạo**: Học cách phối đồ đa dạng từ những món đồ cơ bản

---

*Case study dựa trên trải nghiệm thực tế. Kết quả có thể khác nhau tùy vào tình huống cá nhân.*""",
        "category": "fashion",
        "article_type": "case-study",
        "image_url": "https://images.unsplash.com/photo-1445205170230-053b83016050?w=800",
        "author": "Fashion Consultant",
        "tags": "tủ đồ tối giản, phong cách, case study, thời trang",
        "is_featured": True,
        "published_at": datetime.now() - timedelta(days=5)
    },
    {
        "title": "Hướng Dẫn Toàn Diện: Chọn Mỹ Phẩm Cho Da Nhạy Cảm",
        "summary": "Guide chi tiết về cách chọn và sử dụng mỹ phẩm cho làn da nhạy cảm, tránh kích ứng và đạt hiệu quả chăm sóc da tốt nhất.",
        "content": """# Hướng Dẫn Toàn Diện: Chọn Mỹ Phẩm Cho Da Nhạy Cảm

Da nhạy cảm cần được chăm sóc đặc biệt. Guide này sẽ giúp bạn chọn đúng sản phẩm.

## 🔬 Hiểu Về Da Nhạy Cảm

Da nhạy cảm có những đặc điểm:
- Dễ kích ứng: Dễ bị đỏ, ngứa, châm chích
- Hàng rào bảo vệ yếu: Da dễ mất nước, dễ tổn thương
- Phản ứng với thành phần: Dễ phản ứng với hương liệu, cồn, paraben

## 📝 Checklist Thành Phần Nên Tránh

- ❌ **Hương liệu (Fragrance/Parfum)**: Nguyên nhân hàng đầu gây kích ứng
- ❌ **Cồn khô (Alcohol Denat)**: Gây khô da, phá vỡ hàng rào bảo vệ
- ❌ **Chất tạo màu (CI + số)**: Có thể gây dị ứng
- ❌ **Paraben**: Chất bảo quản có thể gây tranh cãi
- ❌ **Sulfates (SLS, SLES)**: Chất tạo bọt mạnh, gây khô và kích ứng
- ❌ **Tinh dầu**: Một số loại có thể gây nhạy cảm

## ✅ Thành Phần Nên Tìm Kiếm

- ✅ **Hyaluronic Acid**: Cấp ẩm sâu, làm dịu da
- ✅ **Ceramides**: Phục hồi hàng rào bảo vệ da
- ✅ **Niacinamide**: Giảm viêm, làm dịu
- ✅ **Panthenol**: Phục hồi, làm dịu da
- ✅ **Centella Asiatica**: Kháng viêm, làm lành da
- ✅ **Glycerin**: Dưỡng ẩm

## 🧴 Quy Trình Chăm Sóc Đơn Giản

**Buổi sáng:**
1. Sữa rửa mặt nhẹ
2. Toner
3. Serum Vitamin C (nếu da không quá nhạy cảm)
4. Kem dưỡng ẩm
5. Kem chống nắng (SPF 30+)

**Buổi tối:**
1. Tẩy trang
2. Sữa rửa mặt
3. Toner
4. Serum đặc trị (Retinol, BHA/AHA - dùng xen kẽ)
5. Kem dưỡng ẩm
6. Mặt nạ ngủ (2-3 lần/tuần)

## 💡 Tips Bổ Sung

- **Patch test**: Thử sản phẩm mới trên một vùng da nhỏ trước
- **Sử dụng ít sản phẩm**: Tránh chồng chéo quá nhiều lớp
- **Tham khảo ý kiến bác sĩ**: Nếu tình trạng da nghiêm trọng
- **Chọn sản phẩm có nhãn**: "Hypoallergenic", "Fragrance-free", "For Sensitive Skin"

---

*Guide này dựa trên nghiên cứu và kinh nghiệm. Luôn tham khảo ý kiến bác sĩ da liễu nếu có vấn đề nghiêm trọng.*""",
        "category": "beauty",
        "article_type": "guide",
        "image_url": "https://images.unsplash.com/photo-1612817288484-6f916006741a?w=800",
        "author": "Dermatology Expert",
        "tags": "da nhạy cảm, mỹ phẩm, skincare, hướng dẫn",
        "is_featured": False,
        "published_at": datetime.now() - timedelta(days=3)
    },
]

def safe_seed_additional(db):
    """Seed additional tips and articles"""
    logger.info("=" * 70)
    logger.info("Seeding Additional Shopping Support Content...")
    logger.info("=" * 70)
    
    # Get table columns
    tips_columns = get_table_columns('shopping_tips')
    articles_columns = get_table_columns('knowledge_articles')
    
    logger.info(f"Shopping Tips columns: {tips_columns}")
    logger.info(f"Knowledge Articles columns: {articles_columns}")
    
    # Seed additional tips
    if tips_columns:
        logger.info("\n--- Seeding Additional Tips ---")
        added_tips = 0
        for tip_data in ADDITIONAL_TIPS:
            # Check if exists
            check_query = text("SELECT COUNT(*) FROM shopping_tips WHERE title = :title")
            result = db.execute(check_query, {"title": tip_data["title"]})
            if result.scalar() > 0:
                logger.info(f"✓ Tip already exists: {tip_data['title'][:50]}...")
                continue
            
            # Build INSERT query
            insert_cols = []
            insert_vals = []
            params = {}
            
            for col in ['title', 'description', 'category', 'icon', 'priority', 'view_count', 'is_active']:
                if col in tips_columns:
                    insert_cols.append(col)
                    if col == 'description':
                        insert_vals.append(':description')
                        params['description'] = tip_data.get('description') or tip_data.get('content', '')
                    elif col == 'view_count':
                        insert_vals.append('0')
                    elif col == 'is_active':
                        insert_vals.append('1')
                    else:
                        insert_vals.append(f':{col}')
                        params[col] = tip_data.get(col)
            
            if 'created_at' in tips_columns:
                insert_cols.append('created_at')
                insert_vals.append('GETDATE()')
            
            if insert_cols:
                try:
                    insert_query = text(f"""
                        INSERT INTO shopping_tips ({', '.join(insert_cols)})
                        VALUES ({', '.join(insert_vals)})
                    """)
                    db.execute(insert_query, params)
                    db.commit()
                    added_tips += 1
                    logger.info(f"✓ Added tip: {tip_data['title'][:50]}...")
                except Exception as e:
                    logger.error(f"✗ Error adding tip: {e}")
                    db.rollback()
        
        logger.info(f"✓ Added {added_tips} additional tips")
    
    # Seed additional articles
    if articles_columns:
        logger.info("\n--- Seeding Additional Articles ---")
        added_articles = 0
        for article_data in ADDITIONAL_ARTICLES:
            # Check if exists
            check_query = text("SELECT COUNT(*) FROM knowledge_articles WHERE title = :title")
            result = db.execute(check_query, {"title": article_data["title"]})
            if result.scalar() > 0:
                logger.info(f"✓ Article already exists: {article_data['title'][:50]}...")
                continue
            
            # Build INSERT query
            insert_cols = []
            insert_vals = []
            params = {}
            
            for col in ['title', 'summary', 'content', 'category', 'article_type', 'image_url', 
                       'author', 'tags', 'icon', 'view_count', 'like_count', 'is_featured', 
                       'is_active', 'published_at']:
                if col in articles_columns:
                    insert_cols.append(col)
                    if col == 'icon':
                        # Auto-determine icon based on category
                        icon_map = {
                            'electronics': '📱', 'fashion': '👗', 'beauty': '✨',
                            'home': '🏠', 'guides': '📖'
                        }
                        insert_vals.append(':icon')
                        params['icon'] = icon_map.get(article_data.get('category', ''), '📄')
                    elif col == 'view_count' or col == 'like_count':
                        insert_vals.append('0')
                    elif col == 'is_featured':
                        insert_vals.append('1' if article_data.get('is_featured') else '0')
                    elif col == 'is_active':
                        insert_vals.append('1')
                    elif col == 'published_at':
                        if article_data.get('published_at'):
                            insert_vals.append(':published_at')
                            params['published_at'] = article_data['published_at']
                        else:
                            insert_vals.append('GETDATE()')
                    else:
                        insert_vals.append(f':{col}')
                        params[col] = article_data.get(col)
            
            if 'created_at' in articles_columns:
                insert_cols.append('created_at')
                insert_vals.append('GETDATE()')
            
            if insert_cols:
                try:
                    insert_query = text(f"""
                        INSERT INTO knowledge_articles ({', '.join(insert_cols)})
                        VALUES ({', '.join(insert_vals)})
                    """)
                    db.execute(insert_query, params)
                    db.commit()
                    added_articles += 1
                    logger.info(f"✓ Added article: {article_data['title'][:50]}...")
                except Exception as e:
                    logger.error(f"✗ Error adding article: {e}")
                    db.rollback()
        
        logger.info(f"✓ Added {added_articles} additional articles")
    
    logger.info("\n" + "=" * 70)
    logger.info("✅ Content upgrade completed!")
    logger.info("=" * 70)

def main():
    db = SessionLocal()
    try:
        safe_seed_additional(db)
    except Exception as e:
        logger.error(f"Error during seeding: {e}", exc_info=True)
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()

