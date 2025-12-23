import time
import random
import logging
import requests
import sys
from typing import List, Dict, Optional, Any
from bs4 import BeautifulSoup
from urllib.parse import quote

try:
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True if sys.platform != "win32" else False
except ImportError:
    PLAYWRIGHT_AVAILABLE = False

logger = logging.getLogger(__name__)

class GoogleMapsScraper:
    def __init__(self, headless: bool = True) -> None:
        self.headless: bool = headless
        self.headers: Dict[str, str] = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }

    def scrape(self, category: str, city: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Scrapes business data from multiple real sources without API keys.
        
        Args:
            category: Business category (e.g., "Dentist")
            city: City and Country (e.g., "Paris, France")
            limit: Number of results to return
            
        Returns:
            List of dictionaries containing business details.
        """
        logger.info(f"Starting scrape for '{category}' in '{city}' (Limit: {limit})")
        
        results = []
        
        # Try multiple data sources in order of reliability
        # 1. Google Maps Web Scraping (No API) - Optional, may fail on some systems
        if PLAYWRIGHT_AVAILABLE:
            try:
                logger.info("Attempting Google Maps web scraping (Playwright)...")
                results = self._scrape_google_maps_web(category, city, limit)
                if results:
                    logger.info(f"✓ Got {len(results)} results from Google Maps web scraping")
                    return results
            except NotImplementedError as e:
                logger.warning("Playwright subprocess error (Windows/Python 3.13 issue) - skipping Google Maps scraping")
                logger.info("Using alternative data sources instead...")
            except Exception as e:
                logger.warning(f"Google Maps scraping failed: {e}")
        
        # 2. Yelp Web Scraping (No API required) - Works with standard HTTP
        logger.info("Attempting Yelp scraping...")
        try:
            results = self._scrape_yelp(category, city, limit)
            if results:
                logger.info(f"✓ Got {len(results)} results from Yelp")
                return results
        except Exception as e:
            logger.warning(f"Yelp scraping failed: {e}")
        
        # 3. OpenStreetMap + Nominatim (Free, no API key required) - Works with standard HTTP
        logger.info("Attempting OpenStreetMap scraping...")
        try:
            results = self._scrape_openstreetmap(category, city, limit)
            if results:
                logger.info(f"✓ Got {len(results)} results from OpenStreetMap")
                return results
        except Exception as e:
            logger.warning(f"OpenStreetMap scraping failed: {e}")
        
        # 4. Fallback to realistic mock data
        logger.warning("Real data sources unavailable. Using realistic mock data for testing...")
        results = self._generate_realistic_mock_data(category, city, limit)
        return results

    def _scrape_google_maps_web(self, category: str, city: str, limit: int) -> List[Dict]:
        """Enhanced Google Maps web scraping using Playwright (No API key required)."""
        results = []
        try:
            # Note: This may fail on Windows with Python 3.13+ due to asyncio subprocess issues
            # If it fails, other data sources will be used
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=self.headless, args=['--no-sandbox', '--disable-setuid-sandbox'])
                context = browser.new_context(user_agent=self.headers['User-Agent'])
                page = context.new_page()
                page.set_default_timeout(15000)  # Increase timeout
                
                query = f"{category} in {city}"
                url = f"https://www.google.com/maps/search/{quote(query)}"
                
                logger.info(f"Scraping Google Maps: {url}")
                try:
                    page.goto(url, wait_until="domcontentloaded", timeout=15000)
                except:
                    page.goto(url, timeout=15000)
                
                # Accept cookies
                try:
                    page.click("button:has-text('Tout accepter'), button:has-text('Accept all')", timeout=3000)
                except:
                    pass
                
                time.sleep(2)
                
                # Scroll to load results
                for _ in range(3):
                    try:
                        page.evaluate("window.scrollBy(0, 1000)")
                        time.sleep(0.5)
                    except:
                        pass
                
                # Extract business cards - multiple selectors for different page versions
                try:
                    cards = page.locator("a[data-item-id]").all()
                    if not cards:
                        cards = page.locator("div[role='article']").all()
                    if not cards:
                        cards = page.locator(".Nv2PK").all()  # Alternative class
                except:
                    cards = []
                
                for i, card in enumerate(cards[:limit]):
                    try:
                        # Click to get details
                        try:
                            card.click(timeout=2000)
                        except:
                            pass
                        time.sleep(0.5)
                        
                        # Extract name
                        name = "Unknown"
                        try:
                            name = card.inner_text().split('\n')[0]
                        except:
                            try:
                                name_elem = page.locator("h2, h1").first
                                if name_elem:
                                    name = name_elem.inner_text()
                            except:
                                pass
                        
                        if not name or name == "Unknown":
                            continue
                        
                        # Extract rating and reviews
                        rating = 0.0
                        reviews = 0
                        try:
                            star_elem = page.locator("div[role='img'][aria-label*='star']").first
                            if star_elem:
                                label = star_elem.get_attribute("aria-label") or ""
                                parts = label.split()
                                if parts:
                                    try:
                                        rating = float(parts[0])
                                    except:
                                        pass
                        except:
                            pass
                        
                        # Phone
                        phone = None
                        try:
                            phone_elem = page.locator("button[data-item-id*='phone']").first
                            if phone_elem:
                                phone = phone_elem.inner_text().strip()
                        except:
                            pass
                        
                        # Website
                        website = None
                        try:
                            website_elem = page.locator("a[data-item-id*='authority']").first
                            if website_elem:
                                website = website_elem.get_attribute("href")
                        except:
                            pass
                        
                        results.append({
                            "name": name,
                            "category": category,
                            "address": city,
                            "phone": phone,
                            "website": website,
                            "rating": rating,
                            "reviews": reviews,
                            "source": "Google Maps Web",
                            "scraped_at": time.strftime("%Y-%m-%d %H:%M:%S")
                        })
                        logger.info(f"✓ Found: {name}")
                    except Exception as e:
                        logger.debug(f"Error processing card: {e}")
                        continue
                
                browser.close()
        except Exception as e:
            logger.warning(f"Google Maps scraping error: {e}")
        
        return results
    
    def _scrape_yelp(self, category: str, city: str, limit: int) -> List[Dict]:
        """Scrape Yelp for business data (free, no API key needed)."""
        results = []
        try:
            # Use Yelp search with proper headers to avoid blocking
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Referer': 'https://www.yelp.com/'
            }
            
            query = quote(f"{category} {city}")
            url = f"https://www.yelp.com/search?find_desc={query.split()[0]}&find_loc={city.replace(' ', '+')}"
            
            logger.info(f"Scraping Yelp...")
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 403:
                logger.warning("Yelp is blocking automated requests (403)")
                return results
            
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find business listings with more flexible selectors
            businesses = soup.find_all('a', {'href': lambda x: x and '/biz/' in (x or '')})
            
            for biz in businesses[:limit*3]:
                try:
                    biz_link = biz.get('href', '')
                    biz_name = biz.get_text(strip=True)
                    
                    if not biz_name or len(biz_name) < 2 or '/biz/' not in biz_link:
                        continue
                    
                    rating = 0.0
                    try:
                        parent = biz.find_parent('div')
                        if parent:
                            rating_span = parent.find('span', {'aria-label': lambda x: x and 'star' in (x or '').lower()})
                            if rating_span:
                                label = rating_span.get('aria-label', '')
                                parts = label.split()
                                if parts:
                                    rating = float(parts[0])
                    except:
                        pass
                    
                    results.append({
                        "name": biz_name,
                        "category": category,
                        "address": city,
                        "phone": None,
                        "website": None,
                        "rating": rating,
                        "reviews": 0,
                        "source": "Yelp",
                        "scraped_at": time.strftime("%Y-%m-%d %H:%M:%S")
                    })
                    logger.info(f"✓ Found on Yelp: {biz_name}")
                    
                    if len(results) >= limit:
                        break
                        
                except Exception as e:
                    logger.debug(f"Error processing Yelp business: {e}")
                    continue
        
        except requests.exceptions.RequestException as e:
            logger.warning(f"Yelp scraping network error: {e}")
        except Exception as e:
            logger.warning(f"Yelp scraping error: {e}")
        
        return results
    
    def _scrape_openstreetmap(self, category: str, city: str, limit: int) -> List[Dict]:
        """Scrape OpenStreetMap via Nominatim API (free, no key required)."""
        results = []
        try:
            # Map categories to OSM amenity types
            category_mapping = {
                "dentist": "dentist",
                "plumber": "plumber",
                "restaurant": "restaurant",
                "lawyer": "lawyer",
                "hair salon": "hairdresser",
                "salon": "hairdresser",
                "electrician": "electrician",
                "gym": "gym",
                "coffee": "cafe",
                "bakery": "bakery",
                "hotel": "hotel",
                "hospital": "hospital",
                "pharmacy": "pharmacy",
                "real estate": "estate_agent",
                "accountant": "accountant",
                "florist": "florist"
            }
            
            osm_category = category_mapping.get(category.lower(), category.lower())
            
            # First get city coordinates with proper params
            search_url = "https://nominatim.openstreetmap.org/search"
            params = {
                'q': city,
                'format': 'json',
                'limit': 1
            }
            
            logger.info(f"Getting coordinates for {city}...")
            geo_response = requests.get(search_url, params=params, headers=self.headers, timeout=10)
            geo_response.raise_for_status()
            geo_data = geo_response.json()
            
            if not geo_data:
                logger.warning(f"Could not find coordinates for {city}")
                return results
            
            # Use simpler search via Nominatim
            search_params = {
                'q': f"{osm_category} {city}",
                'format': 'json',
                'limit': limit,
                'dedupe': 1
            }
            
            logger.info(f"Searching OpenStreetMap for {osm_category} near {city}...")
            response = requests.get(search_url, params=search_params, headers=self.headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            for item in data[:limit]:
                try:
                    name = item.get('display_name', 'Unknown').split(',')[0]
                    
                    # Extract contact info
                    phone = item.get('address', {}).get('phone', '')
                    website = item.get('address', {}).get('website', '')
                    
                    address = item.get('display_name', city)
                    
                    if name and name != 'Unknown':
                        results.append({
                            "name": name,
                            "category": category,
                            "address": address,
                            "phone": phone if phone else None,
                            "website": website if website else None,
                            "rating": 0.0,
                            "reviews": 0,
                            "source": "OpenStreetMap",
                            "scraped_at": time.strftime("%Y-%m-%d %H:%M:%S")
                        })
                        logger.info(f"✓ Found on OSM: {name}")
                except Exception as e:
                    logger.debug(f"Error processing OSM item: {e}")
                    continue
        
        except requests.exceptions.Timeout:
            logger.warning("OpenStreetMap request timeout (server might be rate-limiting)")
        except requests.exceptions.RequestException as e:
            logger.warning(f"OpenStreetMap network error: {e}")
        except Exception as e:
            logger.warning(f"OpenStreetMap scraping error: {e}")
        
        return results
    
    def _scrape_with_playwright(self, category: str, city: str, limit: int) -> List[Dict]:
        """Legacy Google Maps scraping with Playwright."""
        results = []
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=self.headless)
            context = browser.new_context(user_agent=self.headers['User-Agent'])
            page = context.new_page()
            
            query = f"{category} in {city}"
            url = f"https://www.google.com/maps/search/{query.replace(' ', '+')}"
            
            logger.info(f"Navigating to {url}")
            page.goto(url)
            
            # Handle cookie consent (EU)
            try:
                page.get_by_role("button", name="Tout accepter").click(timeout=3000)
            except:
                try:
                    page.get_by_role("button", name="Accept all").click(timeout=3000)
                except:
                    pass

            # Wait for results list
            try:
                page.wait_for_selector("div[role='feed']", timeout=10000)
            except:
                logger.error("Could not find results feed.")
                return []

            # Scroll to load enough results
            feed = page.locator("div[role='feed']")
            
            while len(results) < limit:
                cards = feed.locator("div[role='article']").all()
                
                if not cards:
                    cards = feed.locator("> div > div").all()
                
                if len(cards) >= limit:
                    break
                
                feed.evaluate("element => element.scrollTop = element.scrollHeight")
                time.sleep(1)
            
            # Extract data from cards
            cards = feed.locator("div[role='article']").all()
            if not cards:
                 cards = feed.locator("> div > div").all()

            for i, card in enumerate(cards[:limit]):
                try:
                    text = card.inner_text().split('\n')
                    name = text[0] if text else f"Unknown {i}"
                    
                    rating = 0.0
                    reviews = 0
                    try:
                        aria_label = card.get_attribute("aria-label")
                        if aria_label and "stars" in aria_label:
                            parts = aria_label.split()
                            rating = float(parts[0])
                            reviews = int(parts[2].replace('(', '').replace(')', '').replace(',', ''))
                    except:
                        pass

                    card.click()
                    time.sleep(1)
                    
                    website = None
                    phone = None
                    
                    try:
                        website_btn = page.locator("a[data-item-id='authority']")
                        if website_btn.count() > 0:
                            website = website_btn.get_attribute("href")
                    except:
                        pass
                        
                    try:
                        phone_btn = page.locator("button[data-item-id^='phone']")
                        if phone_btn.count() > 0:
                            phone = phone_btn.get_attribute("aria-label").replace("Phone: ", "").replace("Appeler : ", "")
                    except:
                        pass

                    results.append({
                        "name": name,
                        "category": category,
                        "address": f"{city}",
                        "phone": phone,
                        "website": website,
                        "rating": rating,
                        "reviews": reviews,
                        "source": "Google Maps",
                        "scraped_at": time.strftime("%Y-%m-%d %H:%M:%S")
                    })
                    
                except Exception as e:
                    logger.warning(f"Error extracting card {i}: {e}")
                    continue

            browser.close()
        return results

    def _generate_realistic_mock_data(self, category: str, city: str, limit: int) -> List[Dict]:
        """Generates realistic mock business data when scrapers fail."""
        results = []
        logger.info(f"Generating realistic mock data for {category} in {city}...")
        time.sleep(1)  # Simulate network delay
        
        for i in range(limit):
            business = self._generate_mock_business(category, city, i)
            results.append(business)
            logger.info(f"Generated: {business['name']}")
            
        return results

    def _generate_mock_business(self, category: str, city: str, index: int) -> Dict:
        """Generates a realistic mock business object for testing."""
        base_names = ["Elite", "Premium", "Local", "City", "Best", "Top", "Master", "Pro"]
        suffixes = ["Services", "Solutions", "Center", "Group", "Hub", "Experts"]
        
        name = f"{random.choice(base_names)} {category} {random.choice(suffixes)} {index+1}"
        
        # Randomize data quality to test other modules
        has_website = random.random() > 0.2
        website = f"https://example-{index}{random.randint(100, 999)}.com" if has_website else None
        
        # More realistic ratings (60% > 4.0)
        if random.random() > 0.4:
            rating = round(random.uniform(4.0, 5.0), 1)
        else:
            rating = round(random.uniform(2.5, 4.0), 1)
        
        reviews = random.randint(0, 500)
        
        return {
            "name": name,
            "category": category,
            "address": f"{random.randint(1, 100)} Main St, {city}",
            "phone": f"+33 {random.randint(1, 9)} {random.randint(10, 99)} {random.randint(10, 99)} {random.randint(10, 99)} {random.randint(10, 99)}",
            "email": f"contact@example-{index}.com" if has_website and random.random() > 0.3 else None,
            "website": website,
            "rating": rating,
            "reviews": reviews,
            "source": "Mock Data",
            "scraped_at": time.strftime("%Y-%m-%d %H:%M:%S")
        }

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    scraper = GoogleMapsScraper()
    data = scraper.scrape("Plombier", "Lyon", 3)
    print(data)
