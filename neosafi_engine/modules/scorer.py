import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class LeadScorer:
    def calculate_score(self, business_data: Dict[str, Any], needs_profile: Dict[str, Any]) -> int:
        """
        Calculates a priority score (0-100) for a lead.
        
        Args:
            business_data: Basic business info.
            needs_profile: Identified digital needs.
            
        Returns:
            Integer score between 0 and 100.
        """
        score = 0
        
        # 1. Critical Needs (High Impact)
        if needs_profile.get("no_website"):
            score += 40
        elif needs_profile.get("broken_link"):
            score += 35
        elif needs_profile.get("slow_website"):
            score += 15
            
        if needs_profile.get("no_ssl"):
            score += 10

        if needs_profile.get("bad_rating"):
            score += 20
            
        if needs_profile.get("low_reviews"):
            score += 10
            
        if needs_profile.get("no_whatsapp"):
            score += 10
            
        if needs_profile.get("needs_seo"):
            score += 5
            
        # 2. Sector Value Multiplier (Optional logic)
        # High value sectors get a boost
        high_value_keywords = ["dentist", "lawyer", "clinic", "hotel", "real estate", "architect"]
        category = business_data.get("category", "").lower()
        
        if any(keyword in category for keyword in high_value_keywords):
            score += 10
            
        # Cap at 100
        return min(score, 100)

if __name__ == "__main__":
    scorer = LeadScorer()
    needs = {"no_website": True, "bad_rating": True}
    print(f"Score: {scorer.calculate_score({'category': 'Dentist'}, needs)}")
