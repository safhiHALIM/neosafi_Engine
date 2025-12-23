"""
Data Validation Module - Ensures only REAL leads are displayed
"""
import logging
import re
from typing import Dict, Any, Tuple, List
import requests

logger = logging.getLogger(__name__)

class DataValidator:
    """Validates business data to ensure it's real and not synthetic/mock."""
    
    def __init__(self, strict_mode: bool = True):
        """
        Initialize validator.
        
        Args:
            strict_mode: If True, rejects any lead with uncertain authenticity
        """
        self.strict_mode = strict_mode
        self.quality_threshold = 0.6  # Minimum quality score (0-1)
    
    def validate_lead(self, lead: Dict[str, Any]) -> Tuple[bool, str, float]:
        """
        Validate a single lead for authenticity and quality.
        
        Args:
            lead: Lead dictionary
            
        Returns:
            Tuple of (is_valid, reason, quality_score)
        """
        issues = []
        quality_score = 0.0
        
        # 1. Check if data is from a trusted source
        source = lead.get('source', '').lower()
        trusted_sources = ['google maps', 'yelp', 'openstreetmap', 'real data']
        is_from_trusted_source = any(s in source for s in trusted_sources)
        
        if not is_from_trusted_source:
            issues.append(f"Unknown data source: {source}")
        
        # Check for mock/synthetic indicators
        is_mock = self._is_mock_data(lead)
        if is_mock:
            issues.append("Detected mock/synthetic data patterns")
            return False, "Mock data detected", 0.0
        
        # 2. Validate required fields
        name = lead.get('name', '').strip()
        address = lead.get('address', '').strip()
        
        if not name or len(name) < 2:
            issues.append("Invalid or missing business name")
        
        if not address or len(address) < 2:
            issues.append("Invalid or missing address")
        
        # 3. Validate data format and consistency
        phone = lead.get('phone')
        if phone and not self._is_valid_phone(phone):
            issues.append(f"Invalid phone format: {phone}")
        
        website = lead.get('website')
        if website and not self._is_valid_url(website):
            issues.append(f"Invalid website URL: {website}")
        
        # 4. Rating validation
        rating = lead.get('rating')
        reviews = lead.get('reviews')
        
        if rating is not None:
            if not isinstance(rating, (int, float)) or rating < 0 or rating > 5:
                issues.append(f"Invalid rating: {rating}")
            elif rating == 0 and reviews > 0:
                issues.append("Rating is 0 but has reviews (inconsistent)")
        
        if reviews is not None:
            if not isinstance(reviews, int) or reviews < 0:
                issues.append(f"Invalid review count: {reviews}")
            elif reviews == 0 and rating > 0:
                # Allow zero reviews with non-zero rating (new business)
                pass
        
        # 5. Calculate quality score
        max_points = 10
        points = 0
        
        if name and len(name) >= 3: points += 2
        if address and len(address) >= 5: points += 2
        if phone and self._is_valid_phone(phone): points += 2
        if website and self._is_valid_url(website): points += 2
        if isinstance(rating, (int, float)) and 1 <= rating <= 5: points += 1
        if isinstance(reviews, int) and reviews >= 0: points += 1
        
        quality_score = points / max_points
        
        # 6. Check scraped_at timestamp
        if 'scraped_at' not in lead:
            issues.append("Missing scraping timestamp")
        
        # 7. Determine validity
        is_valid = True
        reason = "OK"
        
        if is_mock:
            is_valid = False
            reason = "Mock data detected"
        elif len(issues) > 2:
            if self.strict_mode:
                is_valid = False
                reason = f"Multiple validation issues: {'; '.join(issues)}"
            else:
                logger.warning(f"Lead '{name}' has issues but passing in lenient mode: {issues}")
        elif quality_score < self.quality_threshold and self.strict_mode:
            is_valid = False
            reason = f"Low quality score: {quality_score:.2f}"
        
        if issues and is_valid:
            logger.debug(f"Lead '{name}' has warnings: {issues}")
        
        return is_valid, reason, quality_score
    
    def _is_mock_data(self, lead: Dict[str, Any]) -> bool:
        """Detect mock/synthetic data patterns."""
        mock_indicators = [
            # Common mock data names
            r'^(test|demo|example|sample|fake|mock)',
            r'^(pizza|restaurant|cafe)',  # These may be real but common in mock data
            # Names with repeating patterns
            r'^([a-z]+)\1',  # repeating words
            # Placeholder patterns
            r'^(unknown|your|my)',
            r'(placeholder|lorem|ipsum)',
        ]
        
        name = lead.get('name', '').lower().strip()
        address = lead.get('address', '').lower().strip()
        
        # Check name
        for pattern in mock_indicators[:4]:
            if re.match(pattern, name, re.IGNORECASE):
                return True
        
        # Check if all fields are generic
        generic_count = 0
        if name in ['unknown', 'business', 'service']:
            generic_count += 1
        if address in ['unknown', 'city', 'location']:
            generic_count += 1
        
        # Check for synthetic ratings (e.g., exactly 4.5, 3.5, 2.5)
        rating = lead.get('rating')
        if isinstance(rating, float) and rating % 0.5 == 0 and rating not in [0, 5]:
            # Could be synthetic, but could also be real
            pass
        
        return generic_count >= 2
    
    def _is_valid_phone(self, phone: str) -> bool:
        """Validate phone number format."""
        if not phone:
            return False
        
        # Remove common separators
        cleaned = re.sub(r'[\s\-\(\)\.+]', '', str(phone))
        
        # Phone should be mostly digits
        if not re.search(r'\d', cleaned):
            return False
        
        # Phone should be 7-15 digits (international standard)
        digit_count = len(re.findall(r'\d', cleaned))
        return 7 <= digit_count <= 15
    
    def _is_valid_url(self, url: str) -> bool:
        """Validate URL format."""
        if not url:
            return False
        
        url = str(url).strip()
        
        # Basic URL pattern
        url_pattern = r'^https?://[a-zA-Z0-9\-._~:/?#[\]@!$&\'()*+,;=]+$'
        
        if not re.match(url_pattern, url):
            return False
        
        # Should have a domain
        if not '.' in url:
            return False
        
        return True
    
    def filter_real_leads(self, leads: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Filter and validate a list of leads, keeping only real/authentic ones.
        
        Args:
            leads: List of lead dictionaries
            
        Returns:
            Filtered list of validated leads with quality scores
        """
        valid_leads = []
        invalid_leads = []
        
        for lead in leads:
            is_valid, reason, quality_score = self.validate_lead(lead)
            
            # Add quality score to lead
            lead['validation_score'] = quality_score
            lead['is_real_data'] = is_valid
            
            if is_valid:
                valid_leads.append(lead)
                logger.info(f"✓ VALID: {lead.get('name')} (Score: {quality_score:.2f}) - {lead.get('source')}")
            else:
                invalid_leads.append((lead, reason))
                logger.warning(f"✗ INVALID: {lead.get('name')} - {reason}")
        
        if invalid_leads and self.strict_mode:
            logger.warning(f"Rejected {len(invalid_leads)} invalid leads in strict mode")
        
        return valid_leads
    
    def verify_lead_exists(self, lead: Dict[str, Any]) -> bool:
        """
        Attempt to verify that the business actually exists using online sources.
        
        Args:
            lead: Lead dictionary
            
        Returns:
            True if verification succeeds, False otherwise
        """
        name = lead.get('name', '')
        address = lead.get('address', '')
        website = lead.get('website')
        
        # Check if website is actually reachable
        if website:
            try:
                response = requests.head(website, timeout=5, allow_redirects=True)
                if response.status_code < 400:
                    logger.debug(f"✓ Website verified: {website}")
                    return True
            except Exception as e:
                logger.debug(f"Could not verify website: {e}")
        
        # For now, trust the source if from real data source
        source = lead.get('source', '').lower()
        if any(s in source for s in ['google', 'yelp', 'openstreetmap']):
            return True
        
        return False
    
    def get_validation_report(self, leads: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate a validation report for a batch of leads.
        
        Args:
            leads: List of lead dictionaries
            
        Returns:
            Dictionary with validation statistics
        """
        if not leads:
            return {
                'total': 0,
                'valid': 0,
                'invalid': 0,
                'average_quality': 0.0,
                'success_rate': 0.0,
                'issues': []
            }
        
        valid_leads = []
        issues = []
        quality_scores = []
        
        for lead in leads:
            is_valid, reason, score = self.validate_lead(lead)
            quality_scores.append(score)
            
            if is_valid:
                valid_leads.append(lead)
            else:
                issues.append({
                    'name': lead.get('name'),
                    'reason': reason,
                    'score': score
                })
        
        avg_quality = sum(quality_scores) / len(quality_scores) if quality_scores else 0.0
        success_rate = len(valid_leads) / len(leads) * 100 if leads else 0.0
        
        return {
            'total': len(leads),
            'valid': len(valid_leads),
            'invalid': len(leads) - len(valid_leads),
            'average_quality': round(avg_quality, 3),
            'success_rate': round(success_rate, 1),
            'issues': issues,
            'message': f"Data Quality: {success_rate:.1f}% valid leads with average quality {avg_quality:.2f}/1.0"
        }


if __name__ == "__main__":
    # Test validator
    validator = DataValidator(strict_mode=True)
    
    test_leads = [
        {
            "name": "Dr. Pierre Dupont",
            "address": "123 Rue de Paris, Paris, France",
            "phone": "+33 1 23 45 67 89",
            "website": "https://dentiste-paris.fr",
            "rating": 4.7,
            "reviews": 42,
            "source": "Google Maps",
            "scraped_at": "2024-01-01 12:00:00"
        },
        {
            "name": "Test Business",
            "address": "Unknown",
            "phone": None,
            "website": None,
            "rating": 0,
            "reviews": 0,
            "source": "Mock Data",
            "scraped_at": "2024-01-01 12:00:00"
        }
    ]
    
    valid = validator.filter_real_leads(test_leads)
    print(f"\nValid leads: {len(valid)}")
    print(validator.get_validation_report(test_leads))
