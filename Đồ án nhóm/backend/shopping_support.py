"""
Shopping Support - Crawl and manage shopping articles from trusted Vietnamese websites
"""

import logging
import re
from typing import List, Dict, Optional, Any
from datetime import datetime
from urllib.parse import urljoin, urlparse

try:
    import requests
    from bs4 import BeautifulSoup
    HAS_CRAWLER_DEPS = True
except ImportError:
    HAS_CRAWLER_DEPS = False
    logger = logging.getLogger(__name__)
    logger.warning("BeautifulSoup4 and requests not installed. Crawler functionality will be limited.")

import json

logger = logging.getLogger(__name__)

# Trusted Vietnamese shopping/tech websites
TRUSTED_SOURCES = {
    "vnexpress": {
        "base_url": "https://vnexpress.net",
        "shopping_section": "https://vnexpress.net/kinh-doanh",
        "tech_section": "https://vnexpress.net/so-hoa",
        "fashion_section": "https://vnexpress.net/giai-tri",
        "selectors": {
            "article": "article.item-news, article.item-news-common, .item-news",
            "title": "h3.title-news a, h2.title-news a, h3 a, h2 a",
            "summary": ".description, .sapo, .lead",
            "content": ".fck_detail, .Normal",
            "image": "img",
            "date": ".time-count, .time"
        }
    },
    "dantri": {
        "base_url": "https://dantri.com.vn",
        "shopping_section": "https://dantri.com.vn/kinh-doanh.htm",
        "tech_section": "https://dantri.com.vn/suc-manh-so.htm",
        "fashion_section": "https://dantri.com.vn/giai-tri.htm",
        "selectors": {
            "article": "article.article-item, .article-item",
            "title": "h3.article-title a, h2.article-title a, h3 a, h2 a",
            "summary": ".article-excerpt, .sapo",
            "content": ".article-content, .dt-news__content",
            "image": "img",
            "date": ".article-time, .time"
        }
    },
    "vnreview": {
        "base_url": "https://vnreview.vn",
        "shopping_section": "https://vnreview.vn/tu-van",
        "tech_section": "https://vnreview.vn/tu-van",
        "selectors": {
            "article": "article.post-item, .post-item, .item",
            "title": "h3.post-title a, h2.post-title a, h3 a, h2 a",
            "summary": ".post-excerpt, .post-summary, .sapo",
            "content": ".post-content, .content",
            "image": "img",
            "date": ".post-date, .date"
        }
    }
}

# Categories for shopping support
CATEGORIES = {
    "fashion": {
        "name": "Thời Trang",
        "keywords": ["quần áo", "thời trang", "giày dép", "phụ kiện", "mặc đẹp", "outfit"],
        "sources": ["vnexpress", "dantri"]
    },
    "electronics": {
        "name": "Điện Tử & Công Nghệ",
        "keywords": ["máy tính", "điện thoại", "laptop", "tablet", "smartphone", "công nghệ"],
        "sources": ["vnexpress", "dantri", "vnreview"]
    },
    "beauty": {
        "name": "Làm Đẹp",
        "keywords": ["mỹ phẩm", "skincare", "makeup", "chăm sóc da", "son môi"],
        "sources": ["vnexpress", "dantri"]
    },
    "home": {
        "name": "Nội Thất & Gia Dụng",
        "keywords": ["nội thất", "đồ gia dụng", "thiết bị nhà bếp", "đồ trang trí"],
        "sources": ["vnexpress", "dantri"]
    },
    "guides": {
        "name": "Hướng Dẫn Mua Sắm",
        "keywords": ["cách chọn", "hướng dẫn", "kinh nghiệm", "tips", "review"],
        "sources": ["vnexpress", "dantri"]
    }
}


class ShoppingArticleCrawler:
    """Crawler for shopping articles from trusted Vietnamese websites"""
    
    def __init__(self):
        if not HAS_CRAWLER_DEPS:
            raise ImportError("BeautifulSoup4 and requests are required for crawling. Install with: pip install beautifulsoup4 requests lxml")
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        })
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        if not text:
            return ""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove HTML entities
        text = text.replace('&nbsp;', ' ')
        text = text.replace('&amp;', '&')
        text = text.replace('&lt;', '<')
        text = text.replace('&gt;', '>')
        return text.strip()
    
    def extract_article(self, url: str, source: str) -> Optional[Dict[str, Any]]:
        """Extract article content from a URL"""
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            response.encoding = 'utf-8'
            
            soup = BeautifulSoup(response.text, 'html.parser')
            config = TRUSTED_SOURCES.get(source, {})
            selectors = config.get("selectors", {})
            
            # Extract title
            title_elem = soup.select_one(selectors.get("title", "h1"))
            title = self.clean_text(title_elem.get_text()) if title_elem else ""
            
            if not title:
                return None
            
            # Extract summary
            summary_elem = soup.select_one(selectors.get("summary", ".sapo, .description"))
            summary = self.clean_text(summary_elem.get_text()) if summary_elem else ""
            
            # Extract content
            content_elem = soup.select_one(selectors.get("content", ".content, .fck_detail"))
            if content_elem:
                # Remove script and style tags
                for script in content_elem(["script", "style", "iframe"]):
                    script.decompose()
                content = self.clean_text(content_elem.get_text())
            else:
                # Fallback: get all paragraphs
                paragraphs = soup.select("p")
                content = " ".join([self.clean_text(p.get_text()) for p in paragraphs[:10]])
            
            # Extract image
            image_elem = soup.select_one(selectors.get("image", "img"))
            image_url = ""
            if image_elem:
                image_url = image_elem.get("src") or image_elem.get("data-src") or ""
                if image_url and not image_url.startswith("http"):
                    image_url = urljoin(config.get("base_url", ""), image_url)
            
            # Extract date
            date_elem = soup.select_one(selectors.get("date", ".time, .date"))
            published_date = datetime.now()
            if date_elem:
                date_text = date_elem.get_text()
                # Try to parse date (simplified)
                try:
                    # This is a simplified parser - you might want to use dateutil
                    published_date = datetime.now()  # Default to now
                except:
                    pass
            
            return {
                "title": title,
                "summary": summary,
                "content": content[:2000] if len(content) > 2000 else content,  # Limit content length
                "image_url": image_url,
                "source_url": url,
                "source": source,
                "published_date": published_date.isoformat(),
                "category": self._detect_category(title + " " + summary)
            }
        except Exception as e:
            logger.error(f"Error extracting article from {url}: {e}")
            return None
    
    def _detect_category(self, text: str) -> str:
        """Detect article category based on keywords"""
        text_lower = text.lower()
        for cat_id, cat_info in CATEGORIES.items():
            for keyword in cat_info["keywords"]:
                if keyword in text_lower:
                    return cat_id
        return "guides"  # Default category
    
    def crawl_category(self, category: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Crawl articles for a specific category"""
        articles = []
        cat_info = CATEGORIES.get(category, {})
        sources = cat_info.get("sources", [])
        
        for source in sources:
            if source not in TRUSTED_SOURCES:
                continue
            
            config = TRUSTED_SOURCES[source]
            section_url = None
            
            # Determine section URL based on category
            if category == "fashion":
                section_url = config.get("fashion_section")
            elif category == "electronics":
                section_url = config.get("tech_section")
            else:
                section_url = config.get("shopping_section") or config.get("base_url")
            
            if not section_url:
                continue
            
            try:
                # Get list page
                response = self.session.get(section_url, timeout=10, allow_redirects=True)
                if response.status_code == 404:
                    logger.warning(f"URL not found (404): {section_url}, trying base URL")
                    # Try base URL as fallback
                    section_url = config.get("base_url")
                    if section_url:
                        response = self.session.get(section_url, timeout=10, allow_redirects=True)
                
                response.raise_for_status()
                response.encoding = 'utf-8'
                
                soup = BeautifulSoup(response.text, 'html.parser')
                selectors = config.get("selectors", {})
                
                # Find article links - try multiple selector patterns
                article_elems = []
                for selector in [selectors.get("article", "article"), "article", ".item-news", ".article-item"]:
                    article_elems = soup.select(selector)
                    if article_elems:
                        break
                
                if not article_elems:
                    logger.warning(f"No articles found on {section_url} with selectors")
                    continue
                
                article_elems = article_elems[:limit * 2]  # Get more to account for failures
                
                for article_elem in article_elems:
                    if len(articles) >= limit:
                        break
                    
                    # Try multiple title selector patterns
                    title_elem = None
                    for title_selector in [
                        selectors.get("title", "h3 a, h2 a"),
                        "h3 a", "h2 a", "h3.title-news a", "h2.title-news a",
                        "a[href*='/']"
                    ]:
                        title_elem = article_elem.select_one(title_selector)
                        if title_elem:
                            break
                    
                    if not title_elem:
                        continue
                    
                    article_url = title_elem.get("href")
                    if not article_url:
                        continue
                    
                    # Make absolute URL
                    if not article_url.startswith("http"):
                        article_url = urljoin(config.get("base_url", ""), article_url)
                    
                    # Skip if URL looks invalid
                    if not article_url or article_url.endswith('#') or 'javascript:' in article_url:
                        continue
                    
                    # Extract article
                    try:
                        article = self.extract_article(article_url, source)
                        if article and article.get("title"):
                            article["category"] = category
                            articles.append(article)
                    except Exception as e:
                        logger.debug(f"Error extracting article from {article_url}: {e}")
                        continue
                
            except requests.exceptions.HTTPError as e:
                if e.response.status_code == 404:
                    logger.warning(f"URL not found (404): {section_url} for {source}")
                else:
                    logger.error(f"HTTP error crawling {source} for category {category}: {e}")
                continue
            except Exception as e:
                logger.error(f"Error crawling {source} for category {category}: {e}")
                continue
        
        return articles
    
    def search_articles(self, query: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Search articles across all sources"""
        # This is a simplified search - in production, you'd want to use a search engine
        articles = []
        
        # Search in each category
        for category in CATEGORIES.keys():
            cat_articles = self.crawl_category(category, limit=5)
            for article in cat_articles:
                if query.lower() in (article.get("title", "") + " " + article.get("summary", "")).lower():
                    articles.append(article)
                    if len(articles) >= limit:
                        break
            if len(articles) >= limit:
                break
        
        return articles


# Singleton instance
_crawler_instance = None

def get_crawler() -> ShoppingArticleCrawler:
    """Get singleton crawler instance"""
    if not HAS_CRAWLER_DEPS:
        raise ImportError("BeautifulSoup4 and requests are required for crawling. Install with: pip install beautifulsoup4 requests lxml")
    global _crawler_instance
    if _crawler_instance is None:
        _crawler_instance = ShoppingArticleCrawler()
    return _crawler_instance

