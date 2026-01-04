# crawlers.py - Multi-platform crawler module for Sentiview AI
"""
Crawler module for collecting data from various platforms:
- Facebook (posts, comments)
- Shopee (reviews, comments)
- TikTok (comments, captions)
"""

import logging
import time
import re
from typing import List, Dict, Optional, Any
from datetime import datetime
import requests
from bs4 import BeautifulSoup
import random
import os
import json
from concurrent.futures import ThreadPoolExecutor
import threading

logger = logging.getLogger(__name__)

# Try to import Playwright (optional dependency)
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    logger.warning("Playwright not installed. Install with: pip install playwright && playwright install chromium")

# Try to import Selenium (optional dependency)
try:
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.common.exceptions import TimeoutException, WebDriverException
    import undetected_chromedriver as uc
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False
    logger.warning("Selenium not installed. Install with: pip install selenium undetected-chromedriver")

# Thread pool for running Playwright (Sync API) in async context
_playwright_executor = None

def get_playwright_executor():
    """Get or create thread pool executor for Playwright"""
    global _playwright_executor
    if _playwright_executor is None:
        _playwright_executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="playwright")
    return _playwright_executor

# User-Agent for requests
DEFAULT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}


class BaseCrawler:
    """Base class for platform crawlers"""
    
    def __init__(self, platform_name: str):
        self.platform_name = platform_name
        self.session = requests.Session()
        self.session.headers.update(DEFAULT_HEADERS)
        # proxy rotation from env var PROXY_LIST (comma-separated), optional
        self._proxies = []
        try:
            proxy_str = os.environ.get("PROXY_LIST", "")
            self._proxies = [p.strip() for p in proxy_str.split(",") if p.strip()]
        except Exception:
            self._proxies = []
    
    def crawl(self, query: str, limit: int = 100, **kwargs) -> List[Dict[str, Any]]:
        """Main crawl method - to be implemented by subclasses"""
        raise NotImplementedError
    
    def normalize_text(self, text: str) -> str:
        """Normalize Vietnamese text"""
        if not text:
            return ""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text.strip())
        return text

    def _choose_proxy(self) -> Optional[Dict[str, str]]:
        if not self._proxies:
            return None
        p = random.choice(self._proxies)
        return {"http": p, "https": p}


class FacebookCrawler(BaseCrawler):
    """Facebook crawler - uses Graph API or web scraping"""
    
    def __init__(self, access_token: Optional[str] = None):
        super().__init__("facebook")
        self.access_token = access_token
    
    def crawl(self, query: str, limit: int = 100, page_id: Optional[str] = None, **kwargs) -> List[Dict[str, Any]]:
        """
        Crawl Facebook posts/comments
        Note: Requires Facebook Graph API access token for production use
        """
        results = []
        
        if self.access_token:
            # Use Graph API
            try:
                results = self._crawl_graph_api(query, limit, page_id)
            except Exception as e:
                logger.error(f"Facebook Graph API error: {e}")
                results = self._crawl_web_scraping(query, limit)
        else:
            # Fallback to web scraping (limited)
            results = self._crawl_web_scraping(query, limit)
        
        return results
    
    def _crawl_graph_api(self, query: str, limit: int, page_id: Optional[str]) -> List[Dict[str, Any]]:
        """Crawl using Facebook Graph API"""
        results = []
        url = "https://graph.facebook.com/v18.0/search"
        params = {
            "q": query,
            "type": "post",
            "access_token": self.access_token,
            "limit": min(limit, 100)
        }
        
        try:
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            for item in data.get("data", [])[:limit]:
                text = item.get("message", "") or item.get("story", "")
                if text:
                    results.append({
                        "platform": "facebook",
                        "text": self.normalize_text(text),
                        "id": item.get("id"),
                        "created_time": item.get("created_time"),
                        "url": item.get("permalink_url"),
                        "author": item.get("from", {}).get("name", "Unknown"),
                        "query": query
                    })
        except Exception as e:
            logger.error(f"Graph API crawl failed: {e}")
        
        return results
    
    def _crawl_web_scraping(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """Fallback web scraping (demo mode)"""
        logger.warning("Facebook web scraping is limited. Use Graph API for production.")
        results = []
        # Demo data - replace with actual scraping logic
        for i in range(min(limit, 20)):
            results.append({
                "platform": "facebook",
                "text": f"Facebook post về '{query}' - {i+1}: Đây là nội dung mẫu từ Facebook.",
                "id": f"fb_{i}",
                "created_time": datetime.now().isoformat(),
                "url": f"https://facebook.com/post/{i}",
                "author": "Demo User",
                "query": query
            })
        return results


class ShopeeCrawler(BaseCrawler):
    """
    Shopee crawler for product reviews and comments
    
    Note: Shopee has strong bot detection. If you continue to get 403 errors:
    1. Set SHOPEE_USE_MOBILE_API=true to try mobile API endpoint
    2. Use rotating proxies via PROXY_LIST environment variable
    3. For production, consider using Selenium/Playwright for browser automation
    4. Consider using official Shopee API if available
    """

    def __init__(self):
        super().__init__("shopee")
        # Headers giống trình duyệt thật để tránh 403
        self.session.headers.update({
            "Referer": "https://shopee.vn/",
            "Accept": "application/json",
            "Accept-Language": "vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7",
            "Accept-Encoding": "gzip, deflate, br",
            "X-Requested-With": "XMLHttpRequest",
            "Origin": "https://shopee.vn",
            "Connection": "keep-alive",
            "Sec-Fetch-Dest": "empty",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Site": "same-origin",
            "Sec-Ch-Ua": '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
            "Sec-Ch-Ua-Mobile": "?0",
            "Sec-Ch-Ua-Platform": '"Windows"',
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
        })
        self._session_initialized = False
        # Try mobile API as alternative (less protected)
        # Default to true - mobile API is usually less protected
        self._use_mobile_api = os.environ.get("SHOPEE_USE_MOBILE_API", "true").lower() == "true"
        
        # Load cookies from environment if provided
        self._custom_cookies = os.environ.get("SHOPEE_COOKIES", "")
        if self._custom_cookies:
            logger.info(f"✓ Found SHOPEE_COOKIES in environment (length: {len(self._custom_cookies)} chars)")
            logger.info(f"  First 100 chars: {self._custom_cookies[:100]}...")
            # Apply cookies immediately when crawler is initialized
            self._apply_custom_cookies()
        else:
            logger.warning("⚠ No SHOPEE_COOKIES found in environment - requests may be blocked!")
            logger.warning("  Set SHOPEE_COOKIES in .env file or environment variable to avoid 403 errors")
    
    def _apply_custom_cookies(self):
        """Apply custom cookies to session"""
        if not self._custom_cookies:
            return
        
        logger.info("Applying custom cookies from SHOPEE_COOKIES to session...")
        cookie_count = 0
        cookie_names = []
        
        for cookie_pair in self._custom_cookies.split(';'):
            cookie_pair = cookie_pair.strip()
            if '=' in cookie_pair:
                key, value = cookie_pair.split('=', 1)
                key = key.strip()
                value = value.strip()
                
                if key and value:
                    cookie_names.append(key)
                    # Try multiple domain options to ensure cookies are set correctly
                    for domain in ['.shopee.vn', 'shopee.vn']:
                        try:
                            self.session.cookies.set(key, value, domain=domain)
                        except Exception as e:
                            logger.debug(f"Failed to set cookie {key} for domain {domain}: {e}")
                    cookie_count += 1
        
        logger.info(f"✓ Applied {cookie_count} cookies to session: {', '.join(cookie_names[:5])}{'...' if len(cookie_names) > 5 else ''}")
        
        # Verify cookies were set - log all cookies for debugging
        session_cookies = [c.name for c in self.session.cookies]
        logger.info(f"Session now has {len(session_cookies)} cookies: {', '.join(session_cookies[:10])}{'...' if len(session_cookies) > 10 else ''}")
        
        # Also manually set Cookie header to ensure it's sent
        cookie_header_value = "; ".join([f"{c.name}={c.value}" for c in self.session.cookies])
        if cookie_header_value:
            self.session.headers.update({"Cookie": cookie_header_value})
            logger.info(f"✓ Set Cookie header with {len(session_cookies)} cookies")
    
    def _initialize_session(self):
        """Initialize session by visiting Shopee homepage to get cookies"""
        if self._session_initialized:
            return
        
        try:
            logger.info("Initializing Shopee session...")
            
            # Apply custom cookies if available (should already be applied, but double-check)
            if self._custom_cookies:
                self._apply_custom_cookies()
            
            # Visit homepage first to establish session
            resp = self.session.get("https://shopee.vn/", timeout=30, proxies=self._choose_proxy())
            time.sleep(random.uniform(1, 2))
            
            # Visit a category page to get more cookies (only if no custom cookies)
            if not self._custom_cookies:
                try:
                    self.session.get("https://shopee.vn/category", timeout=30, proxies=self._choose_proxy())
                    time.sleep(random.uniform(0.5, 1))
                except Exception:
                    pass
            
            self._session_initialized = True
            logger.info("Shopee session initialized")
        except Exception as e:
            logger.warning(f"Failed to initialize session: {e}")
            self._session_initialized = True  # Mark as attempted to avoid retry loop

    @staticmethod
    def parse_shopee_url(url: str) -> Optional[Dict[str, str]]:
        """Parse Shopee product URL để lấy shop_id và item_id"""
        try:
            url = url.split('?')[0]
            pattern = r'-i\.(\d+)\.(\d+)$'
            match = re.search(pattern, url)
            if match:
                return {"shop_id": match.group(1), "item_id": match.group(2)}

            pattern2 = r'/i\.(\d+)\.(\d+)$'
            match2 = re.search(pattern2, url)
            if match2:
                return {"shop_id": match2.group(1), "item_id": match2.group(2)}

            logger.warning(f"Could not parse Shopee URL: {url}")
            return None
        except Exception as e:
            logger.error(f"Error parsing Shopee URL {url}: {e}")
            return None

    def crawl(self, query: str, limit: int = 100,
              product_id: Optional[str] = None,
              shop_id: Optional[str] = None,
              product_url: Optional[str] = None,
              **kwargs) -> List[Dict[str, Any]]:
        """Crawl Shopee reviews từ URL hoặc từ search"""
        results = []
        if product_url:
            parsed = self.parse_shopee_url(product_url)
            if parsed:
                shop_id = parsed.get("shop_id")
                product_id = parsed.get("item_id")
                logger.info(f"Parsed URL: shop_id={shop_id}, item_id={product_id}")

        if product_id:
            results = self._crawl_product_reviews(product_id, limit, shop_id=shop_id)
        else:
            results = self._crawl_search_reviews(query, limit)

        return results

    def _crawl_product_reviews_mobile(self, product_id: str, limit: int,
                                      shop_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Try mobile API endpoint (sometimes less protected) - supports pagination"""
        results = []
        try:
            # Apply custom cookies if available (before making requests)
            # Cookies should already be applied in __init__, but ensure they're set here too
            if self._custom_cookies:
                self._apply_custom_cookies()
                logger.info(f"Mobile API: Cookies ready - session has {len(self.session.cookies)} cookies")
            
            # Mobile API endpoint
            url = "https://shopee.vn/api/v2/item/get_ratings"
            
            # Mobile headers - updated to look more like real mobile browser
            # Use clean headers to avoid detection
            mobile_headers = {
                "User-Agent": (
                    "Mozilla/5.0 (Linux; Android 11; SM-G998B) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Mobile Safari/537.36"
                ),
                "Accept": "application/json, text/plain, */*",
                "Accept-Language": "vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7",
                "Accept-Encoding": "gzip, deflate, br",
                "Referer": f"https://shopee.vn/product-i.{shop_id}.{product_id}",
                "Origin": "https://shopee.vn",
                "X-Requested-With": "XMLHttpRequest",
                "Connection": "keep-alive",
                "Sec-Fetch-Dest": "empty",
                "Sec-Fetch-Mode": "cors",
                "Sec-Fetch-Site": "same-origin",
            }
            
            # CRITICAL: Ensure cookies are applied BEFORE visiting product page
            # This must be done before ANY requests to Shopee
            if self._custom_cookies:
                logger.info(f"Mobile API: Applying cookies BEFORE visiting product page...")
                self._apply_custom_cookies()
                logger.info(f"Mobile API: Session now has {len(self.session.cookies)} cookies ready for product page visit")
            else:
                logger.warning("Mobile API: No custom cookies - product page visit may be blocked!")
            
            # Visit product page first to establish session (important for mobile API)
            # This request MUST have cookies already applied
            product_page_url = f"https://shopee.vn/product-i.{shop_id}.{product_id}"
            try:
                logger.info(f"Mobile API: Visiting product page WITH cookies ({len(self.session.cookies)} cookies in session)...")
                # Use mobile headers for product page visit too
                resp = self.session.get(product_page_url, headers=mobile_headers, timeout=30, proxies=self._choose_proxy())
                logger.info(f"Mobile API: Product page visit status: {resp.status_code}")
                
                if resp.status_code == 200:
                    # Successfully visited product page - cookies are working!
                    logger.info("✓ Product page visit successful - cookies validated")
                    # Update session cookies from response (may have new cookies)
                    for cookie in resp.cookies:
                        self.session.cookies.set(cookie.name, cookie.value, domain=cookie.domain)
                    
                    # Try to extract any API tokens from the HTML if available
                    try:
                        html_content = resp.text
                        # Shopee sometimes embeds API tokens in HTML - look for common patterns
                        # This is a fallback - the cookies should be enough
                        logger.info("Product page HTML received, checking for embedded tokens...")
                    except Exception:
                        pass
                elif resp.status_code == 403:
                    logger.warning(f"Mobile API: 403 on product page - cookies may not be working correctly")
                    # Log cookies being sent for debugging
                    cookie_header = resp.request.headers.get('Cookie', 'NOT SET')
                    logger.warning(f"Mobile API: Cookie header length: {len(cookie_header)} chars")
                    logger.warning(f"Mobile API: Response headers: {dict(list(resp.headers.items())[:5])}")
                
                # Longer delay after visiting product page to establish session properly
                # Important: Wait longer to let Shopee's server fully establish the session
                time.sleep(random.uniform(3, 5))
                
                # Also visit homepage to get more cookies (only if no custom cookies)
                if not self._custom_cookies:
                    try:
                        self.session.get("https://shopee.vn/", headers=mobile_headers, timeout=30, proxies=self._choose_proxy())
                        time.sleep(random.uniform(1, 2))
                    except Exception:
                        pass
                    
            except Exception as e:
                logger.warning(f"Failed to visit product page for mobile API: {e}")
            
            # Pagination support
            page_size = 59
            offset = 0
            total_fetched = 0
            max_pages = (limit // page_size) + 2  # Add buffer for pagination
            
            logger.info(f"Mobile API: Starting to crawl reviews (limit={limit}, shop_id={shop_id}, item_id={product_id})")
            
            while total_fetched < limit and offset < max_pages * page_size:
                params = {
                    "itemid": product_id,
                    "shopid": shop_id,
                    "limit": page_size,
                    "offset": offset,
                    "filter": 0,
                    "flag": 1,
                    "type": 0
                }
                
                # Delay between requests to avoid rate limiting
                # First request needs longer delay after session setup
                if offset > 0:
                    time.sleep(random.uniform(2, 4))
                else:
                    # Longer delay for first request to let session settle
                    logger.info(f"Mobile API: Waiting before first request to establish session...")
                    time.sleep(random.uniform(3, 5))
                
                try:
                    logger.info(f"Mobile API: Requesting reviews at offset {offset}...")
                    response = self.session.get(url, params=params, headers=mobile_headers, 
                                              timeout=30, proxies=self._choose_proxy())
                    logger.info(f"Mobile API: Response status: {response.status_code}")
                    
                    if response.status_code == 200:
                        data = response.json()
                        ratings = data.get("data", {}).get("ratings", [])
                        
                        if not ratings:
                            logger.info(f"Mobile API: No more ratings at offset {offset}, stopping pagination")
                            break
                        
                        # Process each rating in this page
                        for rating in ratings:
                            if total_fetched >= limit:
                                break
                            
                            comment = rating.get("comment", "")
                            rating_star = rating.get("rating_star", 0)
                            username = rating.get("username", "") or rating.get("author_username", "") or "Anonymous"
                            
                            # Extract images and videos separately
                            image_urls = []
                            video_urls = []
                            media_urls = []  # Combined for backward compatibility
                            
                            # Try multiple possible fields for media
                            medias = rating.get("images") or rating.get("medias") or rating.get("media_list") or []
                            
                            for m in medias:
                                if isinstance(m, str):
                                    # String format - could be image or video
                                    full_url = f"https://cf.shopee.vn/file/{m}"
                                    media_urls.append(full_url)
                                    # Heuristic: videos usually have specific extensions or paths
                                    if ".mp4" in m.lower() or "/video/" in m.lower():
                                        video_urls.append(full_url)
                                    else:
                                        image_urls.append(full_url)
                                elif isinstance(m, dict):
                                    # Dict format - check for type field
                                    media_type = m.get("type", "").lower() or m.get("media_type", "").lower()
                                    u = m.get("url") or m.get("image") or m.get("image_url") or m.get("video_url") or m.get("media_url")
                                    
                                    if u:
                                        # Ensure full URL
                                        if not u.startswith("http"):
                                            u = f"https://cf.shopee.vn/file/{u}"
                                        
                                        media_urls.append(u)
                                        
                                        # Classify as image or video
                                        if media_type == "video" or "video" in u.lower() or ".mp4" in u.lower():
                                            video_urls.append(u)
                                        else:
                                            image_urls.append(u)
                            
                            results.append({
                                "platform": "shopee",
                                "text": self.normalize_text(comment),
                                "id": str(rating.get("userid", f"user_{total_fetched}")),
                                "username": username,
                                "rating": rating_star,
                                "created_time": datetime.fromtimestamp(rating.get("ctime", 0)).isoformat(),
                                "product_id": product_id,
                                "shop_id": shop_id,
                                "query": product_id,
                                "media_urls": media_urls,  # All media (images + videos) for backward compatibility
                                "image_urls": image_urls,  # Images only
                                "video_urls": video_urls,  # Videos only
                                "has_comment": bool(comment),
                                "has_media": len(media_urls) > 0,
                                "has_images": len(image_urls) > 0,
                                "has_videos": len(video_urls) > 0
                            })
                            
                            total_fetched += 1
                        
                        # If we got fewer ratings than page_size, we've reached the end
                        if len(ratings) < page_size:
                            logger.info(f"Mobile API: Reached end of reviews at offset {offset}")
                            break
                        
                        # Move to next page
                        offset += page_size
                        logger.info(f"Mobile API: Fetched {total_fetched}/{limit} reviews so far (offset={offset})")
                    
                    elif response.status_code == 403:
                        logger.warning(f"Mobile API: 403 Forbidden at offset {offset}")
                        if offset == 0:
                            # First request failed, return empty to try desktop API
                            return []
                        else:
                            # Partial success, return what we have
                            logger.info(f"Mobile API: Got blocked but successfully fetched {len(results)} reviews before blocking")
                            break
                    else:
                        logger.warning(f"Mobile API: Status {response.status_code} at offset {offset}")
                        if offset == 0:
                            # First request failed
                            return []
                        else:
                            # Partial success
                            break
                
                except Exception as e:
                    logger.warning(f"Mobile API: Error at offset {offset}: {e}")
                    if offset == 0:
                        return []
                    else:
                        # Return partial results
                        break
            
            if results:
                logger.info(f"Mobile API: Successfully returned {len(results)} reviews")
                return results
            else:
                logger.warning("Mobile API: No reviews fetched")
                return []
                
        except Exception as e:
            logger.warning(f"Mobile API failed with exception: {e}")
            return []

    def _crawl_product_reviews(self, product_id: str, limit: int,
                               shop_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Crawl review cho một sản phẩm cụ thể
        
        Thứ tự thử:
        1. Selenium (undetected-chromedriver) - bypass bot detection tốt nhất
        2. Playwright - browser automation
        3. Mobile API - ít bị chặn hơn
        4. Desktop API - fallback
        5. Demo data - chỉ khi tất cả fail
        """
        
        # Check if demo mode is explicitly enabled (skip all crawling)
        try:
            from backend.config import SHOPEE_USE_DEMO_DATA
            if SHOPEE_USE_DEMO_DATA:
                logger.info(f"Demo Mode Enabled: Generating {limit} reviews for product {product_id}")
                demo_results = self._demo_reviews(limit, product_id, shop_id)
                logger.info(f"✓ Demo Mode: Generated {len(demo_results)} reviews")
                return demo_results
        except ImportError:
            pass
        
        # Try Selenium first (best for bypassing bot detection)
        if SELENIUM_AVAILABLE:
            try:
                logger.info("=" * 60)
                logger.info("SHOPEE CRAWLER: Trying Selenium (undetected-chromedriver)")
                logger.info(f"  Product ID: {product_id}, Shop ID: {shop_id}, Limit: {limit}")
                logger.info("=" * 60)
                
                results = self._crawl_with_selenium(product_id, shop_id, limit)
                if results and len(results) > 0:
                    logger.info(f"✓ SUCCESS: Selenium returned {len(results)} reviews")
                    logger.info("=" * 60)
                    return results
                else:
                    logger.warning("✗ Selenium returned no results, trying Playwright...")
            except Exception as e:
                logger.warning(f"Selenium crawler error: {e}, trying Playwright...")
                logger.debug(f"Selenium error details: {type(e).__name__}: {str(e)}")
        
        # Try Playwright if enabled (bypasses bot detection)
        try:
            from backend.config import SHOPEE_USE_PLAYWRIGHT, SHOPEE_PLAYWRIGHT_HEADLESS, SHOPEE_PLAYWRIGHT_TIMEOUT
            if SHOPEE_USE_PLAYWRIGHT and PLAYWRIGHT_AVAILABLE:
                logger.info("=" * 60)
                logger.info("SHOPEE CRAWLER: Trying Playwright Browser Automation")
                logger.info(f"  Product ID: {product_id}, Shop ID: {shop_id}, Limit: {limit}")
                logger.info("=" * 60)
                
                try:
                    # Run Playwright in thread pool to avoid asyncio conflict
                    executor = get_playwright_executor()
                    future = executor.submit(
                        self._crawl_with_playwright,
                        product_id, shop_id, limit,
                        SHOPEE_PLAYWRIGHT_HEADLESS, SHOPEE_PLAYWRIGHT_TIMEOUT
                    )
                    results = future.result(timeout=120)  # 2 minute timeout
                    if results and len(results) > 0:
                        logger.info(f"✓ SUCCESS: Playwright returned {len(results)} reviews")
                        logger.info("=" * 60)
                        return results
                except Exception as e:
                    logger.warning(f"Playwright crawler error: {e}, falling back to API methods...")
                    logger.debug(f"Playwright error details: {type(e).__name__}: {str(e)}")
                
                logger.warning("✗ Playwright failed or returned no results, trying API methods...")
                logger.info("=" * 60)
        except ImportError:
            pass
        except Exception as e:
            logger.debug(f"Playwright check failed: {e}, using API methods...")
        
        # Try API methods
        logger.info("=" * 60)
        logger.info("SHOPEE CRAWLER: Trying API methods (Mobile/Desktop)")
        logger.info("=" * 60)
        api_results = self._crawl_product_reviews_api(product_id, limit, shop_id)
        if api_results and len(api_results) > 0:
            logger.info(f"✓ SUCCESS: API methods returned {len(api_results)} reviews")
            logger.info("=" * 60)
            return api_results
        
        # All methods failed - use demo data as last resort
        logger.warning("=" * 60)
        logger.warning("⚠️ ALL CRAWLING METHODS FAILED - Using Demo Data")
        logger.warning(f"  Product ID: {product_id}, Shop ID: {shop_id}, Limit: {limit}")
        logger.warning("=" * 60)
        demo_results = self._demo_reviews(limit, product_id, shop_id)
        logger.info(f"✓ Generated {len(demo_results)} demo reviews as fallback")
        return demo_results
    
    def _crawl_with_selenium(self, product_id: str, shop_id: Optional[str], limit: int) -> List[Dict[str, Any]]:
        """Crawl using Selenium with undetected-chromedriver to bypass bot detection"""
        driver = None
        try:
            # Use undetected-chromedriver to bypass bot detection
            # Simplified options for better compatibility
            options = uc.ChromeOptions()
            options.add_argument('--headless=new')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-blink-features=AutomationControlled')
            
            # Try to set experimental options, but handle errors gracefully
            try:
                options.add_experimental_option("excludeSwitches", ["enable-automation"])
            except Exception:
                # Some Chrome versions don't support this, skip it
                pass
            
            try:
                options.add_experimental_option('useAutomationExtension', False)
            except Exception:
                # Some Chrome versions don't support this, skip it
                pass
            
            # Set user agent
            options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
            
            # Initialize driver with error handling
            try:
                driver = uc.Chrome(options=options, version_main=None)
            except Exception as init_error:
                logger.warning(f"Failed to initialize undetected-chromedriver: {init_error}")
                # If undetected-chromedriver fails, skip Selenium and return empty
                # This will allow fallback to other methods (Playwright, API)
                raise Exception(f"Selenium initialization failed: {init_error}")
            
            # Try to hide webdriver property
            try:
                driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            except Exception:
                pass  # Non-critical, continue anyway
            
            # Build product URL
            if not shop_id:
                # Try to get shop_id from product page
                product_url = f"https://shopee.vn/product-i.0.{product_id}"
            else:
                product_url = f"https://shopee.vn/product-i.{shop_id}.{product_id}"
            
            logger.info(f"Selenium: Navigating to {product_url}")
            driver.get(product_url)
            
            # Wait for page to load
            time.sleep(3)
            
            # Scroll to load reviews section
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
            time.sleep(2)
            
            # Try to find and click "Xem thêm đánh giá" button multiple times
            for i in range(5):  # Try clicking "See more" up to 5 times
                try:
                    see_more_buttons = driver.find_elements(By.XPATH, "//button[contains(text(), 'Xem thêm') or contains(text(), 'See more') or contains(@class, 'load-more')]")
                    if see_more_buttons:
                        see_more_buttons[0].click()
                        time.sleep(2)
                        logger.debug(f"Clicked 'See more' button (attempt {i+1})")
                    else:
                        break
                except Exception:
                    break
            
            # Scroll to bottom to load all reviews
            last_height = driver.execute_script("return document.body.scrollHeight")
            scroll_attempts = 0
            while scroll_attempts < 10:  # Max 10 scroll attempts
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
                new_height = driver.execute_script("return document.body.scrollHeight")
                if new_height == last_height:
                    break
                last_height = new_height
                scroll_attempts += 1
            
            # Extract reviews from page using multiple selectors
            reviews = []
            selectors = [
                "[class*='review']",
                "[class*='comment']",
                "[data-testid*='review']",
                ".shopee-product-rating__main",
                ".product-rating__list"
            ]
            
            review_elements = []
            for selector in selectors:
                try:
                    elements = driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        review_elements = elements
                        logger.debug(f"Found {len(elements)} review elements using selector: {selector}")
                        break
                except Exception:
                    continue
            
            # If no reviews found with CSS selectors, try XPath
            if not review_elements:
                try:
                    review_elements = driver.find_elements(By.XPATH, "//div[contains(@class, 'review') or contains(@class, 'rating')]")
                except Exception:
                    pass
            
            logger.info(f"Selenium: Found {len(review_elements)} potential review elements")
            
            for element in review_elements[:limit]:
                try:
                    # Try to extract review text with multiple methods
                    text = ""
                    text_selectors = [
                        "[class*='text']",
                        "[class*='content']",
                        "p",
                        "span",
                        ".review-text",
                        ".comment-text"
                    ]
                    
                    for text_sel in text_selectors:
                        try:
                            text_elem = element.find_element(By.CSS_SELECTOR, text_sel)
                            text = text_elem.text.strip()
                            if text and len(text) > 5:  # Valid review text
                                break
                        except Exception:
                            continue
                    
                    # If still no text, try getting all text from element
                    if not text:
                        text = element.text.strip()
                    
                    # Try to extract rating
                    rating = 5  # default
                    try:
                        # Try multiple rating selectors
                        rating_selectors = [
                            "[class*='rating']",
                            "[class*='star']",
                            ".rating",
                            "[data-rating]"
                        ]
                        
                        for rating_sel in rating_selectors:
                            try:
                                rating_elem = element.find_element(By.CSS_SELECTOR, rating_sel)
                                rating_attr = rating_elem.get_attribute('class') or rating_elem.get_attribute('data-rating') or rating_elem.text
                                # Extract number from rating (1-5)
                                rating_match = re.search(r'[1-5]', str(rating_attr))
                                if rating_match:
                                    rating = int(rating_match.group(0))
                                    break
                            except Exception:
                                continue
                    except Exception:
                        pass
                    
                    if text and len(text) > 3:  # Only add if we have meaningful text
                        reviews.append({
                            "text": text,
                            "rating": rating,
                            "timestamp": datetime.now().isoformat(),
                            "source": "selenium"
                        })
                except Exception as e:
                    logger.debug(f"Error extracting review from element: {e}")
                    continue
            
            if reviews:
                logger.info(f"✓ Selenium extracted {len(reviews)} reviews from page")
                return reviews[:limit]  # Return up to limit
            else:
                logger.warning("Selenium: No reviews extracted from page")
                return []
                
        except Exception as e:
            logger.error(f"Selenium crawler error: {e}", exc_info=True)
            return []
        finally:
            if driver:
                try:
                    driver.quit()
                except Exception:
                    pass
    
    def _crawl_with_playwright(self, product_id: str, shop_id: str, limit: int,
                                headless: bool, timeout: int) -> List[Dict[str, Any]]:
        """
        Helper method to run Playwright crawler in thread pool.
        This is necessary because Playwright sync API cannot run in asyncio loop.
        """
        try:
            with ShopeeCrawlerPlaywright(headless=headless, timeout=timeout) as playwright_crawler:
                return playwright_crawler.crawl_product_reviews(product_id, shop_id, limit)
        except Exception as e:
            logger.error(f"Error in Playwright crawler thread: {e}", exc_info=True)
            return []
    
    def _crawl_product_reviews_api(self, product_id: str, limit: int,
                                   shop_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Fallback API-based crawling method"""
        # Initialize session first
        self._initialize_session()
        
        results = []
        # Try mobile API first if enabled (less protected) - now default to true
        if self._use_mobile_api:
            logger.info("=" * 60)
            logger.info("SHOPEE CRAWLER: Using Mobile API (Solution 1 - Recommended)")
            logger.info(f"  Product ID: {product_id}, Shop ID: {shop_id}, Limit: {limit}")
            logger.info("=" * 60)
            results = self._crawl_product_reviews_mobile(product_id, limit, shop_id)
            if results:
                logger.info(f"✓ SUCCESS: Mobile API returned {len(results)} reviews")
                logger.info("=" * 60)
                return results
            logger.warning("✗ Mobile API failed or returned no results, trying desktop API as fallback")
            logger.info("=" * 60)
        else:
            logger.info("Mobile API is disabled (SHOPEE_USE_MOBILE_API=false), using desktop API directly")
        
        url = "https://shopee.vn/api/v2/item/get_ratings"

        if not shop_id:
            logger.warning(f"shop_id not provided for product {product_id}, trying to fetch from product page")
            try:
                product_url = "https://shopee.vn/api/v2/item/get_detail"
                prod_params = {"itemid": product_id}
                prod_resp = self.session.get(product_url, params=prod_params, timeout=30, proxies=self._choose_proxy())
                if prod_resp.status_code == 200:
                    prod_data = prod_resp.json()
                    shop_id = str(prod_data.get("data", {}).get("shopid", ""))
            except Exception:
                logger.warning("Could not fetch shop_id")

        if not shop_id:
            logger.error("shop_id is required for crawling Shopee reviews")
            return []  # Return empty, let caller decide to use demo data

        # Visit product page first to establish proper session and cookies
        product_page_url = f"https://shopee.vn/product-i.{shop_id}.{product_id}"
        try:
            logger.info(f"Visiting product page to establish session: {product_page_url}")
            self.session.get(product_page_url, timeout=30, proxies=self._choose_proxy())
            time.sleep(random.uniform(2, 3))  # Longer delay to appear more human-like
        except Exception as e:
            logger.warning(f"Failed to visit product page: {e}")

        page_size = 59
        offset = 0
        total_fetched = 0
        max_retries = 3

        while total_fetched < limit:
            params = {
                "itemid": product_id,
                "shopid": shop_id,
                "limit": min(page_size, limit - total_fetched),
                "offset": offset,
                "filter": 0,
                "flag": 1,
                "type": 0
            }
            
            retry_count = 0
            success = False
            
            while retry_count < max_retries and not success:
                try:
                    time.sleep(random.uniform(2, 4))  # Longer delays between requests
                    response = self.session.get(url, params=params, timeout=30, proxies=self._choose_proxy())
                    
                    if response.status_code == 403:
                        retry_count += 1
                        logger.warning(f"403 error at offset {offset}, retry {retry_count}/{max_retries}")
                        
                        if retry_count < max_retries:
                            # Try to refresh session by visiting product page again
                            try:
                                self.session.get(product_page_url, timeout=30, proxies=self._choose_proxy())
                                time.sleep(random.uniform(3, 5))  # Wait longer before retry
                                
                                # Re-initialize session if needed
                                if retry_count == 2:
                                    self._session_initialized = False
                                    self._initialize_session()
                                    self.session.get(product_page_url, timeout=30, proxies=self._choose_proxy())
                                    time.sleep(random.uniform(2, 3))
                            except Exception as e:
                                logger.warning(f"Failed to refresh session: {e}")
                        else:
                            # All retries failed, try HTML scraping as last resort
                            logger.error(f"All retries failed for offset {offset}")
                            if offset == 0:
                                logger.info("Attempting HTML scraping as fallback...")
                                html_results = self._crawl_reviews_from_html(product_id, shop_id, limit)
                                if html_results:
                                    logger.info(f"Successfully scraped {len(html_results)} reviews from HTML")
                                    return html_results
                                logger.warning("HTML scraping also failed")
                                return []  # Return empty, let caller decide to use demo data
                            break
                    elif response.status_code == 200:
                        success = True
                    else:
                        # Other HTTP errors
                        response.raise_for_status()
                        success = True
                        
                except requests.exceptions.HTTPError as e:
                    status_code = getattr(e.response, 'status_code', None)
                    if status_code == 403:
                        # This shouldn't happen since we check before raise_for_status, but handle it anyway
                        retry_count += 1
                        if retry_count >= max_retries:
                            if offset == 0:
                                return []  # Return empty, let caller decide to use demo data
                            break
                    else:
                        logger.error(f"HTTP error at offset {offset}: {e}")
                        if offset == 0:
                            return []  # Return empty, let caller decide to use demo data
                        break
                except Exception as e:
                    logger.error(f"Request error at offset {offset}: {e}")
                    if offset == 0:
                        return []  # Return empty, let caller decide to use demo data
                    break
            
            if not success:
                break
                
            try:
                data = response.json()
                ratings = data.get("data", {}).get("ratings", [])
                if not ratings:
                    break

                for rating in ratings:
                    if total_fetched >= limit:
                        break
                    comment = rating.get("comment", "")
                    rating_star = rating.get("rating_star", 0)
                    username = rating.get("username", "") or rating.get("author_username", "") or "Anonymous"
                    
                    # Extract images and videos separately
                    image_urls = []
                    video_urls = []
                    media_urls = []  # Combined for backward compatibility
                    
                    # Try multiple possible fields for media
                    medias = rating.get("images") or rating.get("medias") or rating.get("media_list") or []
                    
                    for m in medias:
                        if isinstance(m, str):
                            # String format - could be image or video
                            full_url = f"https://cf.shopee.vn/file/{m}"
                            media_urls.append(full_url)
                            # Heuristic: videos usually have specific extensions or paths
                            if ".mp4" in m.lower() or "/video/" in m.lower():
                                video_urls.append(full_url)
                            else:
                                image_urls.append(full_url)
                        elif isinstance(m, dict):
                            # Dict format - check for type field
                            media_type = m.get("type", "").lower() or m.get("media_type", "").lower()
                            u = m.get("url") or m.get("image") or m.get("image_url") or m.get("video_url") or m.get("media_url")
                            
                            if u:
                                # Ensure full URL
                                if not u.startswith("http"):
                                    u = f"https://cf.shopee.vn/file/{u}"
                                
                                media_urls.append(u)
                                
                                # Classify as image or video
                                if media_type == "video" or "video" in u.lower() or ".mp4" in u.lower():
                                    video_urls.append(u)
                                else:
                                    image_urls.append(u)

                    results.append({
                        "platform": "shopee",
                        "text": self.normalize_text(comment),
                        "id": str(rating.get("userid", f"user_{total_fetched}")),
                        "username": username,
                        "rating": rating_star,
                        "created_time": datetime.fromtimestamp(rating.get("ctime", 0)).isoformat(),
                        "product_id": product_id,
                        "shop_id": shop_id,
                        "query": product_id,
                        "media_urls": media_urls,  # All media (images + videos) for backward compatibility
                        "image_urls": image_urls,  # Images only
                        "video_urls": video_urls,  # Videos only
                        "has_comment": bool(comment),
                        "has_media": len(media_urls) > 0,
                        "has_images": len(image_urls) > 0,
                        "has_videos": len(video_urls) > 0
                    })
                    total_fetched += 1

                if len(ratings) < page_size or total_fetched >= limit:
                    break
                offset += page_size
            except Exception as e:
                logger.error(f"Error parsing response at offset {offset}: {e}")
                if offset == 0:
                    return []  # Return empty, let caller decide to use demo data
                break

        return results

    def _crawl_search_reviews(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """Crawl reviews từ kết quả search Shopee"""
        logger.info(f"Searching Shopee for: {query}")
        results = []
        try:
            search_url = "https://shopee.vn/api/v4/search/search_items"
            params = {"keyword": query, "limit": 10, "offset": 0}
            resp = self.session.get(search_url, params=params, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            items = data.get("items", [])
            for item in items[:5]:
                shop_id = str(item.get("shopid"))
                item_id = str(item.get("itemid"))
                reviews = self._crawl_product_reviews(item_id, limit//5, shop_id=shop_id)
                results.extend(reviews)
        except Exception as e:
            logger.error(f"Search crawl failed: {e}")
            results = self._demo_reviews(limit, query, shop_id=None)
        return results

    def _crawl_reviews_from_html(self, product_id: str, shop_id: str, limit: int) -> List[Dict[str, Any]]:
        """Fallback: Try to scrape reviews from product page HTML"""
        results = []
        try:
            product_page_url = f"https://shopee.vn/product-i.{shop_id}.{product_id}"
            logger.info(f"Attempting to scrape reviews from HTML: {product_page_url}")
            
            # Update headers for HTML request
            html_headers = self.session.headers.copy()
            html_headers.update({
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
                "Sec-Fetch-Dest": "document",
                "Sec-Fetch-Mode": "navigate",
            })
            
            response = self.session.get(
                product_page_url, 
                headers=html_headers,
                timeout=30, 
                proxies=self._choose_proxy()
            )
            
            if response.status_code != 200:
                logger.warning(f"HTML page returned status {response.status_code}")
                return results
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Try to find review data in script tags (Shopee often embeds JSON data)
            script_tags = soup.find_all('script')
            for script in script_tags:
                if script.string and 'rating' in script.string.lower():
                    # Try to extract JSON data from script
                    try:
                        # Look for JSON-like structures
                        import json
                        # Shopee embeds data in window.__INITIAL_STATE__ or similar
                        text = script.string
                        # Try to find JSON objects
                        json_start = text.find('{')
                        if json_start != -1:
                            # Try to extract and parse
                            # This is a simplified approach - may need refinement
                            pass
                    except Exception:
                        pass
            
            # Alternative: Try to find review elements in HTML
            # Shopee uses dynamic loading, so reviews might not be in initial HTML
            # But we can try to find any review-related elements
            review_elements = soup.find_all(['div', 'span'], class_=re.compile(r'review|rating|comment', re.I))
            
            if not review_elements:
                logger.warning("No review elements found in HTML")
                return results
            
            # If we found some elements, try to extract data
            # Note: This is a basic implementation - Shopee's HTML structure may vary
            logger.info(f"Found {len(review_elements)} potential review elements")
            
            # Since Shopee uses heavy JavaScript, HTML scraping is limited
            # Return empty to indicate it didn't work, so we fall back to demo
            return results
            
        except Exception as e:
            logger.warning(f"HTML scraping failed: {e}")
            return results

    def _demo_reviews(self, limit: int, product_id: str, shop_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Demo reviews data - sử dụng demo_data module để tạo data phong phú
        """
        try:
            from backend.demo_data import generate_demo_shopee_reviews
            # Reduced logging - no need to log each demo data generation
            logger.debug(f"Using enhanced demo data generator for product {product_id}")
            demo_reviews = generate_demo_shopee_reviews(
                product_id=product_id,
                shop_id=shop_id or "289702258",
                limit=limit
            )
            logger.debug(f"✓ Generated {len(demo_reviews)} demo reviews with realistic data")
            return demo_reviews
        except ImportError:
            logger.warning("demo_data module not found, using simple demo data")
            # Fallback to simple demo data
            demo_texts = [
                f"Sản phẩm {product_id} rất tốt, giao hàng nhanh",
                f"Chất lượng {product_id} không như mong đợi, hơi thất vọng",
                f"{product_id} đẹp nhưng giá hơi cao",
                f"Rất hài lòng với {product_id}, sẽ mua lại",
                f"{product_id} bị lỗi, cần đổi trả"
            ]
            results = []
            for i in range(min(limit, 20)):
                results.append({
                    "platform": "shopee",
                    "text": demo_texts[i % len(demo_texts)],
                    "id": f"shopee_{i}",
                    "rating": (i % 5) + 1,
                    "created_time": datetime.now().isoformat(),
                    "product_id": product_id,
                    "query": product_id,
                    "username": f"user_{i}",
                    "shop_id": shop_id or "demo_shop",
                    "media_urls": [],
                    "has_comment": True,
                    "has_media": False
                })
            return results


class TikTokCrawler(BaseCrawler):
    """TikTok crawler for comments and captions - Enhanced for TikTok Shop"""
    
    def __init__(self):
        super().__init__("tiktok")
        self.session.headers.update({
            "Referer": "https://www.tiktok.com/",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7",
        })
    
    def crawl(self, query: str, limit: int = 100, video_id: Optional[str] = None,
              product_url: Optional[str] = None, **kwargs) -> List[Dict[str, Any]]:
        """
        Crawl TikTok comments and captions
        Supports TikTok Shop product URLs
        """
        results = []
        
        if product_url:
            # Try to extract product/video info from TikTok Shop URL
            parsed = self.parse_tiktok_shop_url(product_url)
            if parsed:
                video_id = parsed.get("video_id")
                product_id = parsed.get("product_id")
                if video_id:
                    results = self._crawl_video_comments(video_id, limit, product_id)
                else:
                    results = self._crawl_product_reviews(product_id, limit)
            else:
                logger.warning(f"Could not parse TikTok Shop URL: {product_url}")
                results = self._demo_comments(limit, query)
        elif video_id:
            results = self._crawl_video_comments(video_id, limit)
        else:
            results = self._crawl_search(query, limit)
        
        return results
    
    def parse_tiktok_shop_url(self, url: str) -> Optional[Dict[str, Any]]:
        """Parse TikTok Shop product URL"""
        try:
            # TikTok Shop URLs can be in various formats
            # Example: https://www.tiktok.com/@username/video/1234567890?product_id=...
            import re
            video_match = re.search(r'/video/(\d+)', url)
            product_match = re.search(r'product[_-]?id=(\d+)', url, re.IGNORECASE)
            
            result = {}
            if video_match:
                result["video_id"] = video_match.group(1)
            if product_match:
                result["product_id"] = product_match.group(1)
            
            return result if result else None
        except Exception as e:
            logger.warning(f"Error parsing TikTok URL: {e}")
            return None
    
    def _crawl_video_comments(self, video_id: str, limit: int, 
                             product_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Crawl comments for a specific video"""
        # TikTok API requires official partnership
        # Enhanced implementation with better data structure
        logger.info(f"Crawling TikTok video comments: {video_id}")
        
        # Try to use TikTok API if available (requires API key)
        tiktok_api_key = os.environ.get("TIKTOK_API_KEY")
        if tiktok_api_key:
            try:
                return self._crawl_video_comments_api(video_id, limit, tiktok_api_key)
            except Exception as e:
                logger.warning(f"TikTok API failed: {e}, falling back to demo data")
        
        # Fallback to demo data with better structure
        return self._demo_comments(limit, video_id, product_id)
    
    def _crawl_video_comments_api(self, video_id: str, limit: int, 
                                  api_key: str) -> List[Dict[str, Any]]:
        """Crawl using TikTok API (if available)"""
        # Placeholder for TikTok API integration
        # Would need official TikTok API access
        logger.warning("TikTok API integration requires official partnership")
        return []
    
    def _crawl_product_reviews(self, product_id: str, limit: int) -> List[Dict[str, Any]]:
        """Crawl product reviews from TikTok Shop"""
        logger.info(f"Crawling TikTok Shop product reviews: {product_id}")
        # TikTok Shop product reviews would require specific API
        # For now, return demo data
        return self._demo_comments(limit, product_id)
    
    def _crawl_search(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """Crawl from search results"""
        logger.info(f"Searching TikTok for: {query}")
        return self._demo_comments(limit, query)
    
    def _demo_comments(self, limit: int, query: str, 
                      product_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Demo comments data with enhanced structure"""
        demo_texts = [
            f"Sản phẩm {query} chất lượng tốt, giao hàng nhanh!",
            f"{query} này đáng mua, giá hợp lý",
            f"Không hài lòng với {query}, chất lượng kém",
            f"{query} làm mình thất vọng",
            f"Rất thích {query}, sẽ mua lại",
            f"{query} đúng như mô tả, 5 sao",
            f"Sản phẩm {query} có vấn đề, cần cải thiện",
            f"{query} tốt nhưng đóng gói chưa cẩn thận"
        ]
        results = []
        ratings = [5, 5, 2, 1, 5, 5, 2, 4]  # Sample ratings
        
        for i in range(min(limit, 50)):
            text_idx = i % len(demo_texts)
            rating = ratings[text_idx] if text_idx < len(ratings) else 3
            
            results.append({
                "platform": "tiktok",
                "text": demo_texts[text_idx],
                "id": f"tiktok_{i}",
                "username": f"user_{i}",
                "rating": rating,
                "created_time": datetime.now().isoformat(),
                "video_id": query if not product_id else None,
                "product_id": product_id,
                "query": query,
                "has_comment": True,
                "has_media": i % 3 == 0,  # Some comments have media
                "media_urls": [f"https://example.com/media_{i}.jpg"] if i % 3 == 0 else []
            })
        return results


class ShopeeCrawlerPlaywright:
    """
    Shopee crawler using Playwright browser automation.
    This bypasses bot detection by using a real browser.
    """
    
    def __init__(self, headless: bool = True, timeout: int = 30000):
        """
        Initialize Playwright crawler
        
        Args:
            headless: Run browser in headless mode (default: True)
            timeout: Page load timeout in milliseconds (default: 30000)
        """
        if not PLAYWRIGHT_AVAILABLE:
            raise ImportError(
                "Playwright is not installed. "
                "Install with: pip install playwright && playwright install chromium"
            )
        self.headless = headless
        self.timeout = timeout
        self.playwright = None
        self.browser = None
        self.page = None
    
    def __enter__(self):
        """Context manager entry"""
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()
    
    def start(self):
        """Start Playwright browser"""
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(
            headless=self.headless,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox',
            ]
        )
        
        # Create context with realistic browser settings
        context = self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent=(
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                'AppleWebKit/537.36 (KHTML, like Gecko) '
                'Chrome/120.0.0.0 Safari/537.36'
            ),
            locale='vi-VN',
            timezone_id='Asia/Ho_Chi_Minh',
        )
        
        # Load cookies from environment if available
        cookies_env = os.environ.get("SHOPEE_COOKIES", "")
        if cookies_env:
            cookies = []
            for cookie_pair in cookies_env.split(';'):
                cookie_pair = cookie_pair.strip()
                if '=' in cookie_pair:
                    key, value = cookie_pair.split('=', 1)
                    key = key.strip()
                    value = value.strip()
                    if key and value:  # Only add non-empty cookies
                        cookies.append({
                            'name': key,
                            'value': value,
                            'domain': '.shopee.vn',
                            'path': '/',
                        })
            if cookies:
                try:
                    # Add cookies to context before creating page
                    context.add_cookies(cookies)
                    logger.info(f"✓ Added {len(cookies)} cookies to Playwright context")
                except Exception as cookie_error:
                    logger.warning(f"Failed to add cookies to Playwright: {cookie_error}")
                    # Continue without cookies - might still work
        else:
            logger.warning("No SHOPEE_COOKIES found in environment. Playwright may be redirected to login.")
        
        self.page = context.new_page()
        logger.info("Playwright browser started")
    
    def close(self):
        """Close Playwright browser"""
        if self.page:
            self.page.close()
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
        logger.info("Playwright browser closed")
    
    def crawl_product_reviews(self, product_id: str, shop_id: str, limit: int = 500) -> List[Dict[str, Any]]:
        """
        Crawl Shopee product reviews using Playwright
        
        Args:
            product_id: Shopee product ID
            shop_id: Shopee shop ID
            limit: Maximum number of reviews to crawl
            
        Returns:
            List of review dictionaries
        """
        if not self.page:
            self.start()
        
        results = []
        product_url = f"https://shopee.vn/product-i.{shop_id}.{product_id}"
        
        try:
            # CRITICAL: Setup response listener BEFORE navigating
            # This ensures we capture all API calls made during page load
            logger.info("Playwright: Setting up API response interceptor...")
            api_responses = []
            all_api_calls = []  # Track all API calls for debugging
            
            def handle_response(response):
                url = response.url
                all_api_calls.append(url)
                
                # Check for ratings/reviews API endpoints (multiple possible patterns)
                if any(keyword in url.lower() for keyword in [
                    '/api/v2/item/get_ratings',
                    '/api/v2/rating',
                    '/api/v2/review',
                    'get_ratings',
                    'rating',
                    'review'
                ]):
                    try:
                        if response.status == 200:
                            data = response.json()
                            api_responses.append(data)
                            logger.info(f"Playwright: ✓ Intercepted ratings API: {url}")
                    except Exception as e:
                        logger.debug(f"Failed to parse API response from {url}: {e}")
            
            # Setup listener before navigation
            self.page.on("response", handle_response)
            
            # Also log all network requests for debugging
            logger.info("Playwright: Monitoring all network requests...")
            
            logger.info(f"Playwright: Navigating to product page: {product_url}")
            
            # Navigate and check for login redirect
            try:
                response = self.page.goto(product_url, wait_until="domcontentloaded", timeout=self.timeout)
                
                # Wait a bit for any redirects
                self.page.wait_for_timeout(2000)
                
                # Check if redirected to login page
                current_url = self.page.url
                page_title = self.page.title()
                
                if "login" in current_url.lower() or "đăng nhập" in page_title.lower():
                    logger.warning(f"Playwright: Redirected to login page: {current_url}")
                    logger.warning("Playwright: Cookies may be expired or invalid. Skipping Playwright method.")
                    return []  # Return empty to trigger fallback
                    
            except Exception as nav_error:
                logger.warning(f"Playwright: Navigation error: {nav_error}")
                # Check current URL even if navigation failed
                try:
                    current_url = self.page.url
                    if "login" in current_url.lower():
                        logger.warning("Playwright: Ended up on login page after navigation error")
                        return []
                except:
                    pass
                # Re-raise to be handled by outer try-except
                raise
            
            # Wait for page to fully load and JavaScript to execute
            self.page.wait_for_timeout(3000)
            
            # CRITICAL: Try to click on "Reviews" tab first
            logger.info("Playwright: Looking for Reviews tab to click...")
            review_tab_selectors = [
                '[class*="product-review"]',
                '[class*="review-tab"]',
                'button:has-text("Đánh giá")',
                'button:has-text("Reviews")',
                'a:has-text("Đánh giá")',
                '[href*="review"]',
                '[data-testid*="review-tab"]'
            ]
            
            for selector in review_tab_selectors:
                try:
                    tab = self.page.query_selector(selector)
                    if tab:
                        logger.info(f"Playwright: Found Reviews tab, clicking...")
                        tab.click()
                        self.page.wait_for_timeout(3000)
                        break
                except Exception:
                    continue
            
            # Scroll to review section first
            try:
                review_section = self.page.query_selector('[class*="product-review"], [class*="rating"], #product-review')
                if review_section:
                    logger.info("Playwright: Scrolling to review section...")
                    review_section.scroll_into_view_if_needed()
                    self.page.wait_for_timeout(2000)
            except Exception:
                pass
            
            # Try to find and click "Xem thêm đánh giá" (See more reviews) button
            try:
                # Multiple possible selectors for "See more reviews" button
                selectors = [
                    'button:has-text("Xem thêm đánh giá")',
                    'button:has-text("Xem thêm")',
                    'button:has-text("See more reviews")',
                    '[class*="view-more"]',
                    '[data-testid*="view-more"]',
                    'button[aria-label*="more"]'
                ]
                for selector in selectors:
                    try:
                        btn = self.page.query_selector(selector)
                        if btn and btn.is_visible():
                            logger.info(f"Playwright: Found 'See more' button, clicking...")
                            btn.click()
                            self.page.wait_for_timeout(3000)
                            break
                    except Exception:
                        continue
            except Exception as e:
                logger.debug(f"Could not find/click 'See more' button: {e}")
            
            # Scroll down multiple times to trigger lazy loading of reviews
            logger.info("Playwright: Scrolling to trigger review loading...")
            for i in range(10):
                self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                self.page.wait_for_timeout(1500)
                # Also try scrolling to review section
                self.page.evaluate("window.scrollTo(0, window.scrollY + 500)")
                self.page.wait_for_timeout(1000)
                if api_responses:
                    logger.info(f"Playwright: Found API responses after scroll {i+1}")
                    break
            
            # Wait a bit more for any delayed API calls
            if not api_responses:
                logger.info("Playwright: Waiting for delayed API calls...")
                self.page.wait_for_timeout(3000)
            
            # Log all API calls for debugging
            rating_apis = [url for url in all_api_calls if any(kw in url.lower() for kw in ['rating', 'review', 'comment', 'rating_list'])]
            if rating_apis:
                logger.info(f"Playwright: Found {len(rating_apis)} rating/review-related API calls:")
                for api_url in rating_apis[:5]:
                    logger.info(f"  - {api_url}")
            elif all_api_calls:
                logger.info(f"Playwright: No rating/review API calls found. Total API calls: {len(all_api_calls)}")
                logger.debug(f"Sample API calls: {all_api_calls[:10]}")
            
            # Extract reviews from intercepted API responses
            if api_responses:
                logger.info(f"Playwright: Found {len(api_responses)} API responses")
                for api_data in api_responses:
                    ratings = api_data.get("data", {}).get("ratings", [])
                    for rating in ratings[:limit]:
                        comment = rating.get("comment", "")
                        rating_star = rating.get("rating_star", 0)
                        username = rating.get("username", "") or rating.get("author_username", "") or "Anonymous"
                        
                        # Extract media
                        images = []
                        videos = []
                        if "images" in rating:
                            images = [img.get("url", "") for img in rating["images"] if img.get("url")]
                        if "videos" in rating:
                            videos = [vid.get("url", "") for vid in rating["videos"] if vid.get("url")]
                        
                        results.append({
                            "platform": "shopee",
                            "text": comment,
                            "id": str(rating.get("cmtid", f"review_{len(results)}")),
                            "username": username,
                            "rating": rating_star,
                            "created_time": rating.get("ctime", datetime.now().timestamp()),
                            "product_id": product_id,
                            "shop_id": shop_id,
                            "has_comment": bool(comment),
                            "has_media": len(images) > 0 or len(videos) > 0,
                            "image_urls": images,
                            "video_urls": videos,
                            "media_urls": images + videos,
                        })
                        
                        if len(results) >= limit:
                            break
                
                if results:
                    logger.info(f"✓ Playwright: Successfully extracted {len(results)} reviews from API responses")
                    return results[:limit]
            
            # Method 2: Extract from embedded JSON data in script tags
            logger.info("Playwright: Attempting to extract from embedded page data...")
            try:
                # Shopee often embeds data in script tags
                page_content = self.page.content()
                soup = BeautifulSoup(page_content, 'html.parser')
                script_tags = soup.find_all('script')
                
                for script in script_tags:
                    if not script.string:
                        continue
                    script_text = script.string
                    
                    # Look for window.__INITIAL_STATE__ or similar
                    if '__INITIAL_STATE__' in script_text or 'window.__STATE__' in script_text:
                        try:
                            # Extract JSON from script
                            json_start = script_text.find('{')
                            json_end = script_text.rfind('}') + 1
                            if json_start != -1 and json_end > json_start:
                                json_str = script_text[json_start:json_end]
                                page_data = json.loads(json_str)
                                
                                # Try to find ratings/reviews in the data structure
                                # Shopee structure varies, so we search recursively
                                def find_ratings(obj, path=""):
                                    if isinstance(obj, dict):
                                        if 'ratings' in obj or 'rating' in obj:
                                            return obj.get('ratings') or obj.get('rating')
                                        for k, v in obj.items():
                                            result = find_ratings(v, f"{path}.{k}")
                                            if result:
                                                return result
                                    elif isinstance(obj, list):
                                        for i, item in enumerate(obj):
                                            result = find_ratings(item, f"{path}[{i}]")
                                            if result:
                                                return result
                                    return None
                                
                                ratings_data = find_ratings(page_data)
                                if ratings_data:
                                    logger.info(f"Playwright: Found ratings in page state!")
                                    # Process ratings_data similar to API response
                        except Exception as e:
                            logger.debug(f"Failed to parse embedded JSON: {e}")
            except Exception as e:
                logger.debug(f"Error extracting from embedded data: {e}")
            
            # Method 3: Extract from HTML/DOM elements
            logger.info("Playwright: Attempting HTML/DOM extraction...")
            try:
                # Try multiple selectors for review elements
                review_selectors = [
                    '[class*="review-item"]',
                    '[class*="rating-item"]',
                    '[class*="comment-item"]',
                    '[data-testid*="review"]',
                    'div[class*="shopee-product-rating"]',
                    '.shopee-product-rating__list-item'
                ]
                
                reviews_html = []
                for selector in review_selectors:
                    try:
                        elements = self.page.query_selector_all(selector)
                        if elements:
                            reviews_html = elements
                            logger.info(f"Playwright: Found {len(reviews_html)} review elements with selector: {selector}")
                            break
                    except Exception:
                        continue
                
                if reviews_html:
                    for i, review_elem in enumerate(reviews_html[:limit]):
                        try:
                            # Extract text
                            text_selectors = [
                                '[class*="comment"]',
                                '[class*="text"]',
                                '[class*="content"]',
                                '.shopee-product-rating__content'
                            ]
                            text = ""
                            for selector in text_selectors:
                                try:
                                    text_elem = review_elem.query_selector(selector)
                                    if text_elem:
                                        text = text_elem.inner_text().strip()
                                        break
                                except Exception:
                                    continue
                            
                            # Extract username
                            username_selectors = [
                                '[class*="username"]',
                                '[class*="author"]',
                                '[class*="name"]'
                            ]
                            username = "Anonymous"
                            for selector in username_selectors:
                                try:
                                    username_elem = review_elem.query_selector(selector)
                                    if username_elem:
                                        username = username_elem.inner_text().strip()
                                        break
                                except Exception:
                                    continue
                            
                            # Extract rating (stars)
                            rating = 0
                            try:
                                # Look for star elements
                                stars = review_elem.query_selector_all('[class*="star"], .shopee-icon-star')
                                if stars:
                                    rating = len([s for s in stars if 'shopee-icon-star--full' in s.get_attribute('class') or 'active' in s.get_attribute('class')])
                                else:
                                    # Try to extract from text
                                    rating_text = review_elem.inner_text()
                                    rating_match = re.search(r'(\d+)\s*sao', rating_text, re.IGNORECASE)
                                    if rating_match:
                                        rating = int(rating_match.group(1))
                            except Exception:
                                pass
                            
                            if text:
                                results.append({
                                    "platform": "shopee",
                                    "text": text,
                                    "id": f"review_html_{i}",
                                    "username": username,
                                    "rating": rating,
                                    "created_time": datetime.now().timestamp(),
                                    "product_id": product_id,
                                    "shop_id": shop_id,
                                    "has_comment": bool(text),
                                    "has_media": False,
                                    "image_urls": [],
                                    "video_urls": [],
                                    "media_urls": [],
                                })
                        except Exception as e:
                            logger.debug(f"Error extracting review {i} from HTML: {e}")
                            continue
                    
                    if results:
                        logger.info(f"✓ Playwright: Successfully extracted {len(results)} reviews from HTML/DOM")
                        return results[:limit]
            except Exception as e:
                logger.debug(f"Error in HTML extraction: {e}")
            
            # Method 4: Try JavaScript-based extraction from live DOM
            if not results:
                logger.info("Playwright: Attempting JavaScript-based DOM extraction...")
                try:
                    js_result = self.page.evaluate("""
                        () => {
                            const results = [];
                            
                            // Try to find all possible review containers
                            const containers = [
                                ...document.querySelectorAll('[class*="product-review"]'),
                                ...document.querySelectorAll('[class*="rating-item"]'),
                                ...document.querySelectorAll('[class*="review-item"]'),
                                ...document.querySelectorAll('[class*="shopee-product-rating"]'),
                                ...document.querySelectorAll('[data-testid*="review"]'),
                            ];
                            
                            containers.forEach((container, idx) => {
                                try {
                                    // Get text content
                                    const textNodes = container.querySelectorAll('p, div[class*="comment"], div[class*="text"], div[class*="content"]');
                                    let text = '';
                                    for (let node of textNodes) {
                                        const txt = node.innerText?.trim() || '';
                                        if (txt.length > 10) {  // Only meaningful text
                                            text = txt;
                                            break;
                                        }
                                    }
                                    
                                    // Get username
                                    const usernameNodes = container.querySelectorAll('[class*="username"], [class*="author"], [class*="name"]');
                                    let username = 'Anonymous';
                                    for (let node of usernameNodes) {
                                        const name = node.innerText?.trim() || '';
                                        if (name) {
                                            username = name;
                                            break;
                                        }
                                    }
                                    
                                    // Get rating (count stars)
                                    const stars = container.querySelectorAll('[class*="star"]');
                                    let rating = 0;
                                    if (stars.length > 0) {
                                        rating = Math.min(5, stars.length);
                                    }
                                    
                                    if (text || username !== 'Anonymous') {
                                        results.push({
                                            text: text,
                                            username: username,
                                            rating: rating,
                                            id: `review_js_${idx}`
                                        });
                                    }
                                } catch(e) {
                                    console.error('Error extracting review:', e);
                                }
                            });
                            
                            return results;
                        }
                    """)
                    
                    if js_result and len(js_result) > 0:
                        logger.info(f"Playwright: ✓ JavaScript DOM extraction found {len(js_result)} reviews")
                        for item in js_result[:limit]:
                            if item.get("text") or item.get("username") != "Anonymous":
                                results.append({
                                    "platform": "shopee",
                                    "text": item.get("text", ""),
                                    "id": item.get("id", f"review_js_{len(results)}"),
                                    "username": item.get("username", "Anonymous"),
                                    "rating": item.get("rating", 0),
                                    "created_time": datetime.now().timestamp(),
                                    "product_id": product_id,
                                    "shop_id": shop_id,
                                    "has_comment": bool(item.get("text")),
                                    "has_media": False,
                                    "image_urls": [],
                                    "video_urls": [],
                                    "media_urls": [],
                                })
                except Exception as e:
                    logger.debug(f"JavaScript DOM extraction failed: {e}")
            
            if not results:
                # Check if we're on login page before giving up
                try:
                    current_url = self.page.url
                    page_title = self.page.title()
                    
                    if "login" in current_url.lower() or "đăng nhập" in page_title.lower():
                        logger.warning("Playwright: Detected login page - cookies may be expired")
                        logger.warning(f"  Page URL: {current_url}")
                        logger.warning(f"  Page title: {page_title}")
                        logger.warning("  Action: Returning empty to trigger API fallback")
                        return []  # Return empty to trigger fallback
                except Exception:
                    pass
                
                logger.warning("Playwright: Could not extract reviews from any method")
                logger.warning("  Debug info:")
                try:
                    # Try to get page info
                    page_info = self.page.evaluate("""
                        () => ({
                            url: window.location.href,
                            title: document.title,
                            bodyText: document.body.innerText.substring(0, 500),
                            hasReviewSection: !!document.querySelector('[class*="review"], [class*="rating"]')
                        })
                    """)
                    logger.warning(f"  Page URL: {page_info.get('url')}")
                    logger.warning(f"  Page title: {page_info.get('title')}")
                    logger.warning(f"  Has review section: {page_info.get('hasReviewSection')}")
                    logger.warning(f"  Body text preview: {page_info.get('bodyText', '')[:200]}...")
                except Exception:
                    pass
            
            return results[:limit]
            
        except PlaywrightTimeoutError:
            logger.error("Playwright: Timeout waiting for page to load")
            return results
        except Exception as e:
            logger.error(f"Playwright: Error crawling reviews: {e}", exc_info=True)
            return results


def get_crawler(platform: str, **kwargs) -> BaseCrawler:
    """Factory function to get appropriate crawler"""
    platform = platform.lower()
    
    if platform == "facebook":
        return FacebookCrawler(access_token=kwargs.get("access_token"))
    elif platform == "shopee":
        return ShopeeCrawler()
    elif platform == "tiktok":
        return TikTokCrawler()
    else:
        raise ValueError(f"Unsupported platform: {platform}")


def crawl_platform(platform: str, query: str, limit: int = 100, **kwargs) -> List[Dict[str, Any]]:
    """Convenience function to crawl any platform"""
    crawler = get_crawler(platform, **kwargs)
    # Support product_url for Shopee
    if platform.lower() == "shopee" and "product_url" in kwargs:
        return crawler.crawl(query, limit, product_url=kwargs.get("product_url"), **kwargs)
    return crawler.crawl(query, limit, **kwargs)

