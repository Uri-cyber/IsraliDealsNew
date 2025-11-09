"""
Web Scraper Module
Scrapes competitor websites for product data, pricing, and marketing information
"""

import requests
from bs4 import BeautifulSoup
import time
import re
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CompetitorScraper:
    """Scrapes competitor websites for analysis"""

    def __init__(self, timeout: int = 30, delay: int = 2,
                 user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"):
        self.timeout = timeout
        self.delay = delay
        self.headers = {
            'User-Agent': user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        }

    def scrape_competitor(self, name: str, url: str, max_products: int = 50) -> Dict[str, Any]:
        """
        Scrape a competitor website

        Args:
            name: Competitor name
            url: Website URL
            max_products: Maximum number of products to scrape

        Returns:
            Dictionary with competitor data
        """
        logger.info(f"Scraping {name} at {url}")

        try:
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')

            # Extract data
            data = {
                "name": name,
                "url": url,
                "scrape_date": datetime.now().isoformat(),
                "products": self._extract_products(soup, max_products),
                "marketing": self._extract_marketing_info(soup),
                "pricing_strategy": self._analyze_pricing(soup),
                "status": "success"
            }

            logger.info(f"Successfully scraped {len(data['products'])} products from {name}")
            time.sleep(self.delay)  # Be polite

            return data

        except requests.RequestException as e:
            logger.error(f"Error scraping {name}: {e}")
            return {
                "name": name,
                "url": url,
                "scrape_date": datetime.now().isoformat(),
                "products": [],
                "error": str(e),
                "status": "error"
            }

    def _extract_products(self, soup: BeautifulSoup, max_products: int) -> List[Dict[str, Any]]:
        """
        Extract product information from the page
        This is a generic scraper - you may need to customize for specific sites
        """
        products = []

        # Try common product container patterns
        product_selectors = [
            'div.product',
            'div.product-item',
            'div.product-card',
            'article.product',
            'li.product',
            'div[data-product]',
            '.product-grid-item',
            '.productCard'
        ]

        product_elements = []
        for selector in product_selectors:
            elements = soup.select(selector)
            if elements:
                product_elements = elements
                break

        # Fallback: look for elements with product-related attributes
        if not product_elements:
            product_elements = soup.find_all(attrs={'data-product-id': True})

        for element in product_elements[:max_products]:
            try:
                product = self._parse_product(element)
                if product.get('title') or product.get('price'):
                    products.append(product)
            except Exception as e:
                logger.debug(f"Error parsing product: {e}")
                continue

        # If still no products, try to extract any pricing and title info
        if not products:
            products = self._fallback_product_extraction(soup, max_products)

        return products

    def _parse_product(self, element: BeautifulSoup) -> Dict[str, Any]:
        """Parse a single product element"""
        product = {}

        # Extract title
        title_selectors = ['h2', 'h3', 'h4', '.product-title', '.title', 'a.product-link']
        for selector in title_selectors:
            title_elem = element.select_one(selector)
            if title_elem:
                product['title'] = title_elem.get_text(strip=True)
                break

        # Extract price
        price_selectors = [
            '.price',
            '.product-price',
            '[data-price]',
            'span[class*="price"]',
            'div[class*="price"]'
        ]
        for selector in price_selectors:
            price_elem = element.select_one(selector)
            if price_elem:
                price_text = price_elem.get_text(strip=True)
                product['price'] = self._parse_price(price_text)
                product['price_raw'] = price_text
                break

        # Extract image
        img = element.find('img')
        if img:
            product['image_url'] = img.get('src') or img.get('data-src')

        # Extract link
        link = element.find('a', href=True)
        if link:
            product['product_url'] = link['href']

        # Extract description/themes
        desc_elem = element.select_one('.description, .product-description, p')
        if desc_elem:
            product['description'] = desc_elem.get_text(strip=True)[:200]

        # Try to identify geek themes
        text_content = element.get_text().lower()
        product['themes'] = self._identify_themes(text_content)

        return product

    def _fallback_product_extraction(self, soup: BeautifulSoup, max_products: int) -> List[Dict[str, Any]]:
        """Fallback method to extract basic product info"""
        products = []

        # Find all elements with price-like patterns
        price_pattern = re.compile(r'\$\d+\.?\d*')
        price_elements = soup.find_all(string=price_pattern)

        for price_elem in price_elements[:max_products]:
            parent = price_elem.parent
            if not parent:
                continue

            # Try to find nearby title
            product = {
                'price_raw': price_elem.strip(),
                'price': self._parse_price(price_elem.strip())
            }

            # Look for title in same parent or nearby
            for heading in parent.find_all(['h1', 'h2', 'h3', 'h4', 'a']):
                title = heading.get_text(strip=True)
                if len(title) > 10 and len(title) < 200:
                    product['title'] = title
                    break

            if product.get('title'):
                products.append(product)

        return products

    def _parse_price(self, price_text: str) -> Optional[float]:
        """Extract numeric price from text"""
        # Remove currency symbols and extra text
        cleaned = re.sub(r'[^\d.,]', '', price_text)
        # Handle different decimal separators
        cleaned = cleaned.replace(',', '.')

        try:
            # Take the first number found
            match = re.search(r'\d+\.?\d*', cleaned)
            if match:
                return float(match.group())
        except (ValueError, AttributeError):
            pass

        return None

    def _identify_themes(self, text: str) -> List[str]:
        """Identify geek/programming themes in text"""
        themes = []

        # Programming languages
        languages = ['python', 'javascript', 'java', 'c++', 'rust', 'go', 'ruby',
                    'php', 'swift', 'kotlin', 'typescript', 'scala']
        for lang in languages:
            if lang in text:
                themes.append(f"programming:{lang}")

        # Frameworks and tools
        frameworks = ['react', 'vue', 'angular', 'django', 'flask', 'node',
                     'docker', 'kubernetes', 'git', 'linux', 'aws']
        for framework in frameworks:
            if framework in text:
                themes.append(f"framework:{framework}")

        # Gaming
        gaming_keywords = ['gaming', 'gamer', 'esports', 'retro', 'nintendo',
                          'playstation', 'xbox', 'pc gaming', 'mmo', 'rpg']
        for keyword in gaming_keywords:
            if keyword in text:
                themes.append(f"gaming:{keyword}")

        # General geek culture
        geek_keywords = ['geek', 'nerd', 'dev', 'developer', 'coder', 'hacker',
                        'open source', 'tech', 'binary', 'code']
        for keyword in geek_keywords:
            if keyword in text:
                themes.append(f"culture:{keyword}")

        return themes

    def _extract_marketing_info(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract marketing-related information"""
        marketing = {
            'homepage_banners': [],
            'promotions': [],
            'messaging': []
        }

        # Look for banners
        banner_selectors = ['.banner', '.hero', '.promo', '[class*="banner"]',
                          '[class*="hero"]', '.announcement']
        for selector in banner_selectors:
            banners = soup.select(selector)
            for banner in banners[:5]:
                text = banner.get_text(strip=True)
                if len(text) > 10:
                    marketing['homepage_banners'].append(text[:200])

        # Look for promotion keywords
        promo_keywords = ['sale', 'discount', 'off', '%', 'deal', 'limited time',
                         'free shipping', 'new arrival', 'exclusive']
        page_text = soup.get_text().lower()
        for keyword in promo_keywords:
            if keyword in page_text:
                marketing['promotions'].append(keyword)

        # Extract meta description for messaging
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc:
            marketing['messaging'].append(meta_desc.get('content', ''))

        return marketing

    def _analyze_pricing(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Analyze pricing strategy from the page"""
        pricing = {
            'strategy': 'unknown',
            'price_range': {},
            'common_price_points': []
        }

        # Extract all prices
        price_pattern = re.compile(r'\$\d+\.?\d*')
        prices = []
        for price_text in soup.find_all(string=price_pattern):
            price = self._parse_price(price_text)
            if price:
                prices.append(price)

        if prices:
            pricing['price_range'] = {
                'min': min(prices),
                'max': max(prices),
                'average': sum(prices) / len(prices)
            }

            # Identify common price points
            from collections import Counter
            price_counter = Counter(prices)
            pricing['common_price_points'] = [
                {'price': price, 'frequency': count}
                for price, count in price_counter.most_common(5)
            ]

            # Determine strategy
            avg_price = pricing['price_range']['average']
            if avg_price < 20:
                pricing['strategy'] = 'budget'
            elif avg_price > 40:
                pricing['strategy'] = 'premium'
            else:
                pricing['strategy'] = 'mid-range'

        return pricing

    def scrape_multiple_competitors(self, competitors: List[Dict[str, str]],
                                   max_products: int = 50) -> Dict[str, Any]:
        """
        Scrape multiple competitor websites

        Args:
            competitors: List of competitor dicts with 'name' and 'url'
            max_products: Max products per competitor

        Returns:
            Dictionary mapping competitor names to their data
        """
        results = {}

        for competitor in competitors:
            name = competitor.get('name', 'Unknown')
            url = competitor.get('url', '')

            if url:
                results[name] = self.scrape_competitor(name, url, max_products)
            else:
                logger.warning(f"No URL provided for {name}")

        return results
