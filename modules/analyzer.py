import logging
import random
import time
import requests
from typing import Dict, Any
from requests.packages.urllib3.exceptions import InsecureRequestWarning

# Suppress insecure request warnings
requests.packages.urllib3.disable_warnings(InsecureRequestWarning)

logger = logging.getLogger(__name__)

class DigitalNeedsAnalyzer:
    def analyze(self, business_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyzes the digital presence of a business to identify needs.
        
        Args:
            business_data: Dictionary containing business info (from scraper).
            
        Returns:
            Dictionary containing the needs profile.
        """
        logger.info(f"Analyzing needs for: {business_data.get('name')}")
        
        needs = {
            "no_website": False,
            "low_reviews": False,
            "bad_rating": False,
            "slow_website": False,
            "no_whatsapp": False,
            "no_ssl": False,
            "needs_seo": False,
            "broken_link": False
        }
        
        # 1. Website Analysis
        website = business_data.get("website")
        if not website:
            needs["no_website"] = True
        else:
            # Real Analysis
            try:
                # Check for SSL in URL
                if not website.startswith("https://"):
                    needs["no_ssl"] = True
                
                start_time = time.time()
                # We use verify=False to inspect content even if SSL is bad, 
                # but we already flagged no_ssl if it was http.
                # If it is https but invalid cert, requests would raise SSLError if verify=True.
                
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                }
                
                response = requests.get(website, timeout=10, headers=headers, verify=False)
                elapsed = time.time() - start_time
                
                if response.status_code >= 400:
                    needs["broken_link"] = True
                
                if elapsed > 3.0:
                    needs["slow_website"] = True
                    
                content = response.text.lower()
                if "whatsapp" not in content and "wa.me" not in content:
                    needs["no_whatsapp"] = True
                    
                # Simple SEO check
                if "<title>" not in content or "<meta name=\"description\"" not in content:
                    needs["needs_seo"] = True
                    
            except requests.RequestException as e:
                logger.warning(f"Website check failed for {website}: {e}")
                needs["broken_link"] = True
                
                # Fallback to simulation if it looks like a mock URL
                if "example-" in website:
                    if "https" not in website:
                        needs["no_ssl"] = True
                    if random.random() > 0.7: needs["slow_website"] = True
                    if random.random() > 0.6: needs["no_whatsapp"] = True
                    if random.random() > 0.5: needs["needs_seo"] = True

        # 2. Google Maps Analysis
        rating = business_data.get("rating", 0)
        reviews = business_data.get("reviews", 0)
        
        if rating < 4.2:
            needs["bad_rating"] = True
        
        if reviews < 20:
            needs["low_reviews"] = True
            
        return needs

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    analyzer = DigitalNeedsAnalyzer()
    sample_biz = {
        "name": "Test Biz",
        "website": "http://insecure.com",
        "rating": 3.5,
        "reviews": 5
    }
    print(analyzer.analyze(sample_biz))
