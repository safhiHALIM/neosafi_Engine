import csv
import json
import os
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)

class OutputManager:
    def __init__(self, output_dir: str = "data"):
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

    def save_leads(self, leads: List[Dict], filename: str = "leads.csv"):
        """
        Saves the processed leads to a CSV file.
        """
        if not leads:
            logger.warning("No leads to save.")
            return

        filepath = os.path.join(self.output_dir, filename)
        
        # Flatten the dictionary for CSV
        flat_leads = []
        for lead in leads:
            flat_lead = lead.copy()
            # Flatten nested dicts if any (like needs_profile or offer)
            if "needs_profile" in lead:
                for k, v in lead["needs_profile"].items():
                    flat_lead[f"need_{k}"] = v
                del flat_lead["needs_profile"]
            
            if "offer" in lead:
                for k, v in lead["offer"].items():
                    flat_lead[f"offer_{k}"] = v
                del flat_lead["offer"]
                
            flat_leads.append(flat_lead)

        keys = flat_leads[0].keys()
        
        try:
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=keys)
                writer.writeheader()
                writer.writerows(flat_leads)
            logger.info(f"Leads saved to {filepath}")
        except Exception as e:
            logger.error(f"Error saving CSV: {e}")

    def save_json(self, leads: List[Dict], filename: str = "leads.json"):
        filepath = os.path.join(self.output_dir, filename)
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(leads, f, indent=2, ensure_ascii=False)
            logger.info(f"Leads saved to {filepath}")
        except Exception as e:
            logger.error(f"Error saving JSON: {e}")

if __name__ == "__main__":
    manager = OutputManager()
    manager.save_leads([{"name": "Test", "needs_profile": {"no_website": True}}])
