import csv
import json
import os
import logging
from typing import List, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class OutputManager:
    def __init__(self, output_dir: str = "data"):
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

    def _validate_lead(self, lead: Dict[str, Any]) -> bool:
        """Validate that a lead has essential data, email and phone."""
        required_fields = ["name", "category"]
        for field in required_fields:
            if not lead.get(field):
                logger.warning(f"Lead missing required field: {field}")
                return False

        # Email validation (simple regex)
        email = lead.get("email", "")
        if email:
            import re
            email_regex = r"^[\w\.-]+@[\w\.-]+\.[a-zA-Z]{2,}$"
            if not re.match(email_regex, email):
                logger.warning(f"Lead has invalid email: {email}")
                return False
        # If email is required, uncomment below:
        # else:
        #     logger.warning("Lead missing email.")
        #     return False

        # Phone validation (simple, at least 8 digits)
        phone = lead.get("phone", "")
        if phone:
            import re
            digits = re.sub(r"\D", "", phone)
            if len(digits) < 8:
                logger.warning(f"Lead has invalid phone: {phone}")
                return False
        # If phone is required, uncomment below:
        # else:
        #     logger.warning("Lead missing phone.")
        #     return False

        return True

    def _clean_lead_for_csv(self, lead: Dict[str, Any]) -> Dict[str, Any]:
        """Clean and flatten lead data for CSV export."""
        flat_lead = {}
        
        for key, value in lead.items():
            if isinstance(value, dict):
                for sub_key, sub_value in value.items():
                    flat_lead[f"{key}_{sub_key}"] = sub_value
            elif isinstance(value, (list, dict)):
                flat_lead[key] = json.dumps(value, ensure_ascii=False)
            else:
                flat_lead[key] = value
        
        return flat_lead

    def save_leads(self, leads: List[Dict], filename: str = "leads.csv"):
        """
        Saves the processed leads to a CSV file with proper formatting.
        """
        if not leads:
            logger.warning("No leads to save.")
            return

        valid_leads = [lead for lead in leads if self._validate_lead(lead)]
        
        if not valid_leads:
            logger.error("No valid leads to save.")
            return

        filepath = os.path.join(self.output_dir, filename)
        
        flat_leads = [self._clean_lead_for_csv(lead) for lead in valid_leads]
        
        all_keys = set()
        for lead in flat_leads:
            all_keys.update(lead.keys())
        
        keys = sorted(all_keys)
        
        try:
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=keys, extrasaction='ignore')
                writer.writeheader()
                for lead in flat_leads:
                    row = {k: lead.get(k, '') for k in keys}
                    writer.writerow(row)
            logger.info(f"Leads saved to {filepath} ({len(valid_leads)} valid leads)")
        except Exception as e:
            logger.error(f"Error saving CSV: {e}")

    def save_json(self, leads: List[Dict], filename: str = "leads.json"):
        """
        Saves leads to JSON with validation and metadata.
        """
        valid_leads = [lead for lead in leads if self._validate_lead(lead)]
        
        filepath = os.path.join(self.output_dir, filename)
        output_data = {
            "metadata": {
                "exported_at": datetime.now().isoformat(),
                "total_leads": len(valid_leads),
                "valid_leads": len(valid_leads),
                "invalid_leads": len(leads) - len(valid_leads)
            },
            "leads": valid_leads
        }
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, indent=2, ensure_ascii=False)
            logger.info(f"Leads saved to {filepath} ({len(valid_leads)} valid leads)")
        except Exception as e:
            logger.error(f"Error saving JSON: {e}")
    
    def save_summary(self, leads: List[Dict], filename: str = "summary.txt"):
        """
        Saves a human-readable summary of leads for quick review.
        """
        valid_leads = [lead for lead in leads if self._validate_lead(lead)]
        
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write("=" * 80 + "\n")
                f.write("NEOSAFI ENGINE - LEADS SUMMARY\n")
                f.write("=" * 80 + "\n\n")
                f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Total Leads: {len(valid_leads)}\n\n")
                
                for i, lead in enumerate(valid_leads, 1):
                    f.write(f"\n{'─' * 80}\n")
                    f.write(f"LEAD #{i}: {lead.get('name', 'N/A')}\n")
                    f.write(f"{'─' * 80}\n")
                    f.write(f"Category: {lead.get('category', 'N/A')}\n")
                    f.write(f"Address: {lead.get('address', 'N/A')}\n")
                    f.write(f"Phone: {lead.get('phone', 'N/A')}\n")
                    f.write(f"Website: {lead.get('website', 'N/A')}\n")
                    f.write(f"Rating: {lead.get('rating', 'N/A')}/5\n")
                    f.write(f"Reviews: {lead.get('reviews', 'N/A')}\n\n")
                    
                    if lead.get('needs_profile'):
                        f.write("IDENTIFIED NEEDS:\n")
                        for need, status in lead['needs_profile'].items():
                            if status:
                                f.write(f"  • {need}\n")
                    
                    if lead.get('offer'):
                        offer = lead['offer']
                        f.write(f"\nPRIMARY OPPORTUNITY:\n")
                        f.write(f"  Need: {offer.get('primary_need', 'N/A')}\n")
                        f.write(f"  Pain Point: {offer.get('pain_point', 'N/A')}\n")
                        f.write(f"  Solution: {offer.get('solution', 'N/A')}\n")
                        f.write(f"\nOUTREACH MESSAGE:\n")
                        f.write(f"{offer.get('email', 'N/A')}\n")
                    
                    f.write("\n")
                
                f.write("\n" + "=" * 80 + "\n")
                f.write(f"END OF REPORT\n")
                f.write("=" * 80 + "\n")
            
            logger.info(f"Summary saved to {filepath}")
        except Exception as e:
            logger.error(f"Error saving summary: {e}")

if __name__ == "__main__":
    manager = OutputManager()
    manager.save_leads([{"name": "Test", "needs_profile": {"no_website": True}}])
