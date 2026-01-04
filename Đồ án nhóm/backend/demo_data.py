# demo_data.py - Professional Demo Data Generator for Shopee Product Reviews
"""
Tạo demo data phong phú, đa dạng và thực tế cho Shopee product reviews
Mỗi lần gọi sẽ tạo ra kết quả khác nhau dựa trên product_id để đảm bảo đa dạng
"""

import random
import hashlib
from datetime import datetime, timedelta
from typing import List, Dict, Any

# ============================================
# EXTENSIVE REVIEW TEMPLATES - Đa dạng và thực tế
# ============================================

# Positive reviews - Nhiều patterns khác nhau
POSITIVE_REVIEWS_DETAILED = [
    "Sản phẩm rất tốt, chất lượng cao hơn mong đợi. Đóng gói cẩn thận, giao hàng nhanh. Rất hài lòng!",
    "Hàng đẹp, đúng như mô tả. Shop tư vấn nhiệt tình, shipper giao hàng đúng giờ. Sẽ ủng hộ shop tiếp!",
    "Rất hài lòng với sản phẩm này. Chất lượng tốt, giá cả hợp lý. Đáng mua lắm!",
    "Sản phẩm đẹp, chất lượng tốt. Giao hàng nhanh, đóng gói cẩn thận. Cảm ơn shop!",
    "Hàng về đúng hẹn, đẹp như hình. Shop nhiệt tình, phản hồi nhanh. Rất recommend!",
    "Chất lượng sản phẩm rất tốt, đúng mô tả. Đóng gói chắc chắn, giao hàng đúng hẹn. Hài lòng!",
    "Sản phẩm đẹp, chất lượng cao. Shop tư vấn kỹ, giao hàng nhanh. Rất đáng mua!",
    "Hàng đẹp, chất lượng tốt, giá cả hợp lý. Shop phục vụ tốt, sẽ mua lại!",
    "Rất hài lòng với chất lượng sản phẩm. Đóng gói cẩn thận, giao hàng nhanh. Recommend!",
    "Sản phẩm tốt, đúng mô tả. Shop nhiệt tình, phản hồi nhanh. Sẽ ủng hộ shop tiếp!",
    "Chất lượng tuyệt vời, vượt quá mong đợi. Đóng gói kỹ lưỡng, giao hàng siêu nhanh. 5 sao!",
    "Sản phẩm đẹp như hình, chất lượng cao cấp. Shop uy tín, giao hàng đúng hẹn. Rất recommend!",
    "Hàng về nhanh, đẹp, chất lượng tốt. Shop tư vấn nhiệt tình, phục vụ chu đáo. Sẽ mua lại!",
    "Rất hài lòng! Sản phẩm đúng mô tả, chất lượng tốt. Đóng gói cẩn thận, giao hàng nhanh.",
    "Sản phẩm tốt, giá cả hợp lý. Shop phục vụ tốt, phản hồi nhanh. Đáng mua!",
]

POSITIVE_REVIEWS_SHORT = [
    "Rất tốt, hài lòng!",
    "Đẹp, chất lượng tốt!",
    "Giao hàng nhanh, đúng mô tả!",
    "Rất recommend!",
    "Sẽ mua lại!",
    "Tuyệt vời!",
    "Hài lòng!",
    "Đáng mua!",
    "Chất lượng tốt!",
    "Shop uy tín!",
]

POSITIVE_REVIEWS_WITH_EMOJI = [
    "Sản phẩm rất tốt! 👍👍👍 Giao hàng nhanh, đóng gói cẩn thận. Rất hài lòng! 😊",
    "Hàng đẹp như hình! ⭐⭐⭐⭐⭐ Shop nhiệt tình, sẽ ủng hộ tiếp! 💯",
    "Chất lượng tuyệt vời! 🎉 Đáng mua lắm! Recommend! 👌",
    "Rất hài lòng! 😍 Sản phẩm đúng mô tả, giá cả hợp lý. 5 sao! ⭐⭐⭐⭐⭐",
    "Tuyệt vời! 🎊 Shop uy tín, giao hàng nhanh. Sẽ mua lại! 💪",
]

POSITIVE_REVIEWS_WITH_PRICE = [
    "Sản phẩm tốt, giá cả hợp lý so với chất lượng. Đáng mua!",
    "Chất lượng tốt, giá rẻ hơn ngoài cửa hàng. Rất hài lòng!",
    "Giá cả phải chăng, chất lượng vượt mong đợi. Recommend!",
    "Sản phẩm đẹp, giá tốt. Shop thường xuyên có khuyến mãi. Sẽ mua lại!",
    "Chất lượng cao, giá cả hợp lý. Đáng đồng tiền bát gạo!",
]

POSITIVE_REVIEWS_WITH_SHOP = [
    "Shop nhiệt tình, tư vấn kỹ. Sản phẩm đẹp, giao hàng nhanh. Sẽ ủng hộ shop tiếp!",
    "Shop uy tín, phục vụ tốt. Hàng đẹp, đúng mô tả. Rất hài lòng!",
    "Shop phản hồi nhanh, giao hàng đúng hẹn. Sản phẩm chất lượng tốt. Recommend!",
    "Shop tư vấn nhiệt tình, đóng gói cẩn thận. Hàng đẹp như hình. 5 sao!",
    "Shop uy tín, sản phẩm chất lượng. Giao hàng nhanh, đóng gói kỹ. Sẽ mua lại!",
]

# Negative reviews - Đa dạng patterns
NEGATIVE_REVIEWS_DETAILED = [
    "Sản phẩm không như mô tả, chất lượng kém. Hàng về bị hỏng, rất thất vọng!",
    "Hàng bị lỗi, không đúng với hình ảnh. Shop phản hồi chậm, không hài lòng lắm.",
    "Chất lượng sản phẩm không tốt, dễ hỏng. Giao hàng chậm, đóng gói không cẩn thận.",
    "Sản phẩm kém chất lượng, không đúng mô tả. Shop tư vấn không nhiệt tình.",
    "Hàng về bị lỗi, phải đổi lại. Shop xử lý chậm, không hài lòng.",
    "Chất lượng không như mong đợi, giá cả không xứng đáng. Không recommend.",
    "Sản phẩm bị lỗi, không sử dụng được. Shop phản hồi chậm, không hài lòng.",
    "Hàng không đúng với hình, chất lượng kém. Giao hàng chậm, đóng gói sơ sài.",
    "Sản phẩm dễ hỏng, không bền. Shop không hỗ trợ tốt, rất thất vọng!",
    "Chất lượng sản phẩm kém, không đúng mô tả. Không nên mua sản phẩm này.",
    "Hàng về bị vỡ, đóng gói không cẩn thận. Shop không chịu trách nhiệm, rất tức!",
    "Sản phẩm kém chất lượng, giá quá cao. Không đáng mua, thất vọng!",
    "Hàng bị lỗi, phải đổi lại mất thời gian. Shop xử lý không tốt.",
    "Chất lượng không tốt, dễ hỏng sau vài lần sử dụng. Không recommend.",
    "Sản phẩm không đúng mô tả, hình ảnh đẹp nhưng thực tế kém. Thất vọng!",
]

NEGATIVE_REVIEWS_SHORT = [
    "Không như mô tả!",
    "Chất lượng kém!",
    "Hàng bị lỗi!",
    "Không hài lòng!",
    "Thất vọng!",
    "Không recommend!",
    "Giao hàng chậm!",
    "Đóng gói sơ sài!",
    "Shop phản hồi chậm!",
    "Không đáng mua!",
]

NEGATIVE_REVIEWS_WITH_ISSUES = [
    "Sản phẩm bị lỗi ngay khi nhận hàng, phải đổi lại. Rất bất tiện!",
    "Hàng về bị vỡ, đóng gói không cẩn thận. Shop không chịu trách nhiệm.",
    "Sản phẩm dễ hỏng sau 1 tuần sử dụng. Chất lượng kém, không bền.",
    "Hàng không đúng size như mô tả. Phải đổi lại, mất thời gian.",
    "Sản phẩm có mùi lạ, không an toàn. Không dám sử dụng.",
    "Màu sắc không đúng với hình, chênh lệch nhiều. Thất vọng!",
    "Sản phẩm bị thiếu phụ kiện như mô tả. Shop không giải quyết.",
    "Hàng về bị ẩm mốc, có vẻ là hàng tồn kho. Không hài lòng!",
]

# Neutral reviews
NEUTRAL_REVIEWS = [
    "Sản phẩm ổn, không có gì đặc biệt. Giao hàng đúng hẹn, đóng gói ổn.",
    "Chất lượng sản phẩm bình thường, đúng với giá tiền. Shop phục vụ ổn.",
    "Sản phẩm ok, không tốt cũng không tệ. Giao hàng đúng hẹn.",
    "Hàng về đúng hẹn, chất lượng bình thường. Shop phục vụ ổn, không có gì phàn nàn.",
    "Sản phẩm đúng mô tả, chất lượng bình thường. Giao hàng đúng hẹn, đóng gói ổn.",
    "Ổn, không có gì nổi bật. Giá cả hợp lý, chất lượng bình thường.",
    "Sản phẩm tạm được, đúng với giá tiền. Không có gì đặc biệt.",
    "Chất lượng bình thường, không tốt cũng không tệ. Giao hàng đúng hẹn.",
]

# Mixed reviews (có cả positive và negative aspects)
MIXED_REVIEWS = [
    "Sản phẩm đẹp nhưng giá hơi cao. Chất lượng tốt, giao hàng nhanh.",
    "Chất lượng ổn nhưng đóng gói không cẩn thận. Sản phẩm đúng mô tả.",
    "Hàng đẹp, giá tốt nhưng giao hàng hơi chậm. Shop nhiệt tình.",
    "Sản phẩm tốt nhưng thiếu phụ kiện. Chất lượng đúng mô tả.",
    "Đẹp, chất lượng tốt nhưng size hơi nhỏ so với mô tả. Shop phục vụ tốt.",
]

# ============================================
# USERNAMES - Đa dạng tên người Việt
# ============================================

USERNAMES = [
    "Nguyễn Văn A", "Trần Thị B", "Lê Văn C", "Phạm Thị D", "Hoàng Văn E",
    "Phan Thị F", "Vũ Văn G", "Đặng Thị H", "Bùi Văn I", "Đỗ Thị K",
    "Ngô Văn L", "Dương Thị M", "Lý Văn N", "Nguyễn Minh P", "Trần Hoàng Q",
    "Lê Hương R", "Phạm Đức S", "Hoàng Lan T", "Vũ Minh U", "Đặng Hoa V",
    "Bùi Thanh X", "Đỗ Quang Y", "Ngô Thị Z", "Dương Văn AA", "Lý Thị BB",
    "Nguyễn Đức CC", "Trần Hoa DD", "Lê Minh EE", "Phạm Lan FF", "Hoàng Thị GG",
    "Vũ Văn HH", "Đặng Quang II", "Bùi Thị JJ", "Đỗ Minh KK", "Ngô Lan LL",
    "Dương Văn MM", "Lý Thị NN", "Nguyễn Hoa OO", "Trần Đức PP", "Lê Quang QQ",
]

# ============================================
# MEDIA URLS - Đa dạng và thực tế
# ============================================

SAMPLE_IMAGE_URLS = [
    "https://cf.shopee.vn/file/abc123def456_product_image_1.jpg",
    "https://cf.shopee.vn/file/xyz789uvw012_product_image_2.jpg",
    "https://cf.shopee.vn/file/mno345pqr678_product_image_3.jpg",
    "https://cf.shopee.vn/file/pqr901stu234_product_image_4.jpg",
    "https://cf.shopee.vn/file/vwx567yza890_product_image_5.jpg",
    "https://cf.shopee.vn/file/bcd234efg567_product_image_6.jpg",
    "https://cf.shopee.vn/file/hij890klm123_product_image_7.jpg",
    "https://cf.shopee.vn/file/nop456qrs789_product_image_8.jpg",
]

SAMPLE_VIDEO_URLS = [
    "https://cf.shopee.vn/file/video_review_1.mp4",
    "https://cf.shopee.vn/file/video_review_2.mp4",
    "https://cf.shopee.vn/file/video_review_3.mp4",
    "https://cf.shopee.vn/file/video_review_4.mp4",
]

# ============================================
# PRODUCT-SPECIFIC VARIATIONS
# ============================================

def get_product_variation_seed(product_id: str) -> int:
    """Generate a seed based on product_id to ensure consistent variation per product"""
    hash_obj = hashlib.md5(product_id.encode())
    return int(hash_obj.hexdigest()[:8], 16)

def get_product_profile(product_id: str) -> Dict[str, Any]:
    """
    Generate product-specific profile to ensure different products have different characteristics
    This makes product comparison more realistic
    """
    seed = get_product_variation_seed(product_id)
    random.seed(seed)
    
    # Base rating (3.5 - 4.8) - mỗi sản phẩm có rating profile khác nhau
    base_rating = 3.5 + (seed % 130) / 100  # 3.5 to 4.8
    
    # Rating distribution profile
    if base_rating >= 4.5:
        # Excellent product - more 5 stars
        rating_weights = {5: 0.55, 4: 0.25, 3: 0.10, 2: 0.06, 1: 0.04}
    elif base_rating >= 4.0:
        # Good product
        rating_weights = {5: 0.45, 4: 0.30, 3: 0.15, 2: 0.07, 1: 0.03}
    elif base_rating >= 3.5:
        # Average product
        rating_weights = {5: 0.30, 4: 0.25, 3: 0.25, 2: 0.12, 1: 0.08}
    else:
        # Below average product
        rating_weights = {5: 0.20, 4: 0.20, 3: 0.25, 2: 0.20, 1: 0.15}
    
    # Media percentage (varies by product)
    media_percentage = 0.25 + (seed % 20) / 100  # 25% to 45%
    
    # Review length preference
    prefer_detailed = (seed % 3) != 0  # 2/3 products prefer detailed reviews
    
    random.seed()  # Reset to system random
    
    return {
        "base_rating": base_rating,
        "rating_weights": rating_weights,
        "media_percentage": media_percentage,
        "prefer_detailed": prefer_detailed,
        "seed": seed
    }

# ============================================
# MAIN GENERATOR FUNCTION
# ============================================

def generate_demo_shopee_reviews(product_id: str, shop_id: str = "289702258", limit: int = 100) -> List[Dict[str, Any]]:
    """
    Tạo demo data phong phú, đa dạng và thực tế cho Shopee product reviews
    Mỗi sản phẩm sẽ có profile khác nhau để đảm bảo đa dạng khi so sánh
    
    Args:
        product_id: Product ID (dùng để tạo variation)
        shop_id: Shop ID
        limit: Số lượng reviews muốn tạo
        
    Returns:
        List of review dictionaries với đầy đủ thông tin, đa dạng và thực tế
    """
    # Get product-specific profile
    profile = get_product_profile(product_id)
    rating_weights = profile["rating_weights"]
    media_percentage = profile["media_percentage"]
    prefer_detailed = profile["prefer_detailed"]
    
    results = []
    
    # Generate rating distribution based on product profile
    rating_distribution = []
    for rating, weight in rating_weights.items():
        count = int(limit * weight)
        rating_distribution.extend([rating] * count)
    
    # Ensure we have exactly 'limit' reviews
    while len(rating_distribution) < limit:
        # Add more based on weights
        rating = random.choices(
            list(rating_weights.keys()),
            weights=list(rating_weights.values())
        )[0]
        rating_distribution.append(rating)
    
    # Trim if over limit
    rating_distribution = rating_distribution[:limit]
    random.shuffle(rating_distribution)
    
    # Generate reviews with variety
    for i in range(limit):
        rating = rating_distribution[i]
        
        # Select review text based on rating and product profile
        if rating >= 4:
            # Positive reviews - mix of different types
            review_type = random.choices(
                ["detailed", "short", "emoji", "price", "shop", "mixed"],
                weights=[0.4, 0.2, 0.1, 0.1, 0.1, 0.1] if prefer_detailed else [0.2, 0.3, 0.15, 0.15, 0.1, 0.1]
            )[0]
            
            if review_type == "detailed":
                text = random.choice(POSITIVE_REVIEWS_DETAILED)
            elif review_type == "short":
                text = random.choice(POSITIVE_REVIEWS_SHORT)
            elif review_type == "emoji":
                text = random.choice(POSITIVE_REVIEWS_WITH_EMOJI)
            elif review_type == "price":
                text = random.choice(POSITIVE_REVIEWS_WITH_PRICE)
            elif review_type == "shop":
                text = random.choice(POSITIVE_REVIEWS_WITH_SHOP)
            else:
                text = random.choice(POSITIVE_REVIEWS_DETAILED)
                
            # Add variations
            if i % 7 == 0:
                text += " Giao hàng rất nhanh!"
            elif i % 7 == 1:
                text += " Đóng gói cẩn thận."
            elif i % 7 == 2:
                text += " Sẽ mua lại."
            elif i % 7 == 3:
                text += " Rất recommend!"
            elif i % 7 == 4:
                text += " Shop uy tín!"
            elif i % 7 == 5:
                text += " Chất lượng vượt mong đợi!"
            else:
                text += " Hài lòng!"
                
        elif rating == 3:
            # Neutral reviews - sometimes mix with positive/negative
            if random.random() < 0.3:
                text = random.choice(MIXED_REVIEWS)
            else:
                text = random.choice(NEUTRAL_REVIEWS)
        else:
            # Negative reviews - mix of different types
            review_type = random.choices(
                ["detailed", "short", "issues"],
                weights=[0.5, 0.2, 0.3]
            )[0]
            
            if review_type == "detailed":
                text = random.choice(NEGATIVE_REVIEWS_DETAILED)
            elif review_type == "short":
                text = random.choice(NEGATIVE_REVIEWS_SHORT)
            else:
                text = random.choice(NEGATIVE_REVIEWS_WITH_ISSUES)
        
        # Add product-specific variation
        variation_seed = (hash(product_id) + i) % 100
        if variation_seed < 10:
            # 10% có mention về giá
            price_mentions = [" Giá cả hợp lý.", " Giá hơi cao.", " Giá tốt so với chất lượng."]
            text += random.choice(price_mentions)
        elif variation_seed < 20:
            # 10% có mention về giao hàng
            delivery_mentions = [" Giao hàng nhanh.", " Giao hàng hơi chậm.", " Giao hàng đúng hẹn."]
            text += random.choice(delivery_mentions)
        
        # Create timestamp - spread over 90 days with some clustering
        days_ago = random.randint(0, 90)
        # Some reviews are more recent (clustering)
        if random.random() < 0.3:
            days_ago = random.randint(0, 30)  # 30% trong 30 ngày gần đây
        
        created_time = datetime.now() - timedelta(days=days_ago)
        ctime = int(created_time.timestamp())
        
        # Media - based on product profile
        has_images = random.random() < media_percentage
        has_videos = random.random() < (media_percentage * 0.3)  # Videos less common
        
        image_urls = []
        video_urls = []
        
        if has_images:
            num_images = random.choices([1, 2, 3], weights=[0.5, 0.3, 0.2])[0]
            # Generate unique image URLs based on product_id and index
            for img_idx in range(num_images):
                img_hash = hashlib.md5(f"{product_id}_{i}_{img_idx}".encode()).hexdigest()[:12]
                image_urls.append(f"https://cf.shopee.vn/file/{img_hash}_product_{product_id}_img_{img_idx}.jpg")
        
        if has_videos:
            num_videos = random.choice([1, 2])
            for vid_idx in range(num_videos):
                vid_hash = hashlib.md5(f"{product_id}_{i}_vid_{vid_idx}".encode()).hexdigest()[:12]
                video_urls.append(f"https://cf.shopee.vn/file/{vid_hash}_review_{product_id}_vid_{vid_idx}.mp4")
        
        media_urls = image_urls + video_urls
        
        # Username - ensure variety
        base_username = random.choice(USERNAMES)
        # Add variation to make unique
        if i % 15 == 0:
            username = f"{base_username}_{i}"
        elif i % 20 == 0:
            username = f"{base_username} {i}"
        else:
            username = base_username
        
        # Some reviews have comments (replies)
        has_comment = random.random() < 0.15  # 15% có shop reply
        
        results.append({
            "platform": "shopee",
            "text": text,
            "id": f"demo_cmtid_{product_id}_{i}_{hashlib.md5(f'{product_id}_{i}'.encode()).hexdigest()[:8]}",
            "username": username,
            "rating": rating,
            "created_time": created_time.isoformat(),
            "ctime": ctime,
            "product_id": product_id,
            "shop_id": shop_id,
            "query": product_id,
            "has_comment": has_comment,
            "has_media": len(media_urls) > 0,
            "has_images": len(image_urls) > 0,
            "has_videos": len(video_urls) > 0,
            "image_urls": image_urls,
            "video_urls": video_urls,
            "media_urls": media_urls,
        })
    
    # Final shuffle để random thứ tự
    random.shuffle(results)
    
    return results


def get_demo_product_info(product_id: str, shop_id: str = "289702258") -> Dict[str, Any]:
    """
    Tạo demo product info với variation dựa trên product_id
    
    Returns:
        Dict với product information - mỗi product_id sẽ có info khác nhau
    """
    profile = get_product_profile(product_id)
    base_rating = profile["base_rating"]
    
    # Calculate total reviews based on product_id (variation)
    seed = get_product_variation_seed(product_id)
    total_reviews = 50 + (seed % 450)  # 50-500 reviews
    total_ratings = total_reviews + (seed % 100)  # Slightly more ratings than reviews
    
    return {
        "product_id": product_id,
        "shop_id": shop_id,
        "product_name": f"Demo Product {product_id}",
        "average_rating": round(base_rating, 2),
        "total_ratings": total_ratings,
        "total_reviews": total_reviews,
    }
