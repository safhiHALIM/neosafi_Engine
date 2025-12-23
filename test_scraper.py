#!/usr/bin/env python
"""Test scraper with real data sources"""

from modules.scraper import GoogleMapsScraper
from modules.analyzer import DigitalNeedsAnalyzer

if __name__ == "__main__":
    scraper = GoogleMapsScraper(headless=True)
    analyzer = DigitalNeedsAnalyzer()
    
    print("\n" + "="*70)
    print("TESTING REAL DATA SCRAPING (No API Keys, Playwright-Free Fallback)")
    print("="*70)
    
    # Get 3 real leads
    leads = scraper.scrape('Restaurant', 'Paris', 3)
    
    if leads:
        print(f"\n✓ Successfully scraped {len(leads)} real leads!")
        for i, lead in enumerate(leads, 1):
            print(f"\n--- Lead {i} ---")
            print(f"  Name: {lead.get('name', 'Unknown')}")
            print(f"  Website: {lead.get('website', 'N/A')}")
            print(f"  Phone: {lead.get('phone', 'N/A')}")
            print(f"  Rating: {lead.get('rating', 'N/A')}")
            print(f"  Source: {lead.get('source', 'Unknown')}")
            
            # Analyze the lead
            try:
                analysis = analyzer.analyze(lead)
                needs_found = [k for k, v in analysis.items() if v]
                if needs_found:
                    print(f"  Identified Needs: {', '.join(needs_found)}")
                else:
                    print(f"  Identified Needs: None (good digital presence)")
            except Exception as e:
                print(f"  Analysis error: {e}")
    else:
        print("\n✗ No leads found")
    
    print("\n" + "="*70 + "\n")

