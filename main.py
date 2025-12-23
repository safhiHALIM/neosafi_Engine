import argparse
import logging
import sys
from neosafi_engine.modules.scraper import GoogleMapsScraper
from neosafi_engine.modules.analyzer import DigitalNeedsAnalyzer
from neosafi_engine.modules.scorer import LeadScorer
from neosafi_engine.modules.generator import OfferGenerator
from neosafi_engine.modules.output import OutputManager

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("NeoSafiEngine")

def main():
    parser = argparse.ArgumentParser(description="NeoSafi Local Business Lead Engine")
    parser.add_argument("--category", type=str, help="Business category (e.g., 'Dentist')")
    parser.add_argument("--city", type=str, help="City to target (e.g., 'Paris')")
    parser.add_argument("--limit", type=int, default=5, help="Number of leads to scrape")
    parser.add_argument("--headless", action="store_true", help="Run browser in headless mode")
    
    args = parser.parse_args()
    
    # Interactive mode if arguments are missing
    if not args.category or not args.city:
        print("\n--- NeoSafi Lead Engine ---\n")
        category = args.category or input("Enter Business Category (e.g., Pizza): ")
        city = args.city or input("Enter City (e.g., Lyon): ")
        limit = args.limit
    else:
        category = args.category
        city = args.city
        limit = args.limit

    # Initialize Modules
    scraper = GoogleMapsScraper(headless=args.headless)
    analyzer = DigitalNeedsAnalyzer()
    scorer = LeadScorer()
    generator = OfferGenerator()
    output_manager = OutputManager(output_dir="neosafi_engine/data")

    # 1. Scrape
    logger.info(f"Step 1: Scraping {limit} {category} in {city}...")
    leads = scraper.scrape(category, city, limit)
    
    processed_leads = []

    # Process each lead
    for lead in leads:
        logger.info(f"Processing: {lead['name']}")
        
        # 2. Analyze Needs
        needs = analyzer.analyze(lead)
        lead['needs_profile'] = needs
        
        # 3. Score
        score = scorer.calculate_score(lead, needs)
        lead['priority_score'] = score
        
        # 4. Generate Offer
        offer = generator.generate_offer(lead, needs)
        lead['offer'] = offer
        
        processed_leads.append(lead)

    # Sort by Priority Score
    processed_leads.sort(key=lambda x: x['priority_score'], reverse=True)

    # 5. Output
    logger.info("Step 5: Saving results...")
    # Sanitize filenames
    safe_city = city.replace('"', '').replace("'", "")
    safe_category = category.replace('"', '').replace("'", "")
    
    csv_file = f"leads_{safe_city}_{safe_category}.csv"
    json_file = f"leads_{safe_city}_{safe_category}.json"
    summary_file = f"summary_{safe_city}_{safe_category}.txt"
    
    output_manager.save_leads(processed_leads, filename=csv_file)
    output_manager.save_json(processed_leads, filename=json_file)
    output_manager.save_summary(processed_leads, filename=summary_file)
    
    print("\n--- PROCESS COMPLETED ---")
    print(f"Generated {len(processed_leads)} leads.")
    if processed_leads:
        try:
            print(f"Top Lead: {processed_leads[0]['name']} (Score: {processed_leads[0]['priority_score']})")
        except UnicodeEncodeError:
            print(f"Top Lead: {processed_leads[0]['name'].encode('ascii', 'ignore').decode()} (Score: {processed_leads[0]['priority_score']})")
            
    print("\n[OUTPUT] Files saved to 'neosafi_engine/data/':")
    print(f"  [OK] {csv_file}")
    print(f"  [OK] {json_file}")
    print(f"  [OK] {summary_file}")

if __name__ == "__main__":
    main()
