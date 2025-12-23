import streamlit as st
import pandas as pd
import time
import sys
import os
import asyncio

# Set Windows-specific event loop policy for Playwright compatibility
if os.name == 'nt':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from neosafi_engine.modules.scraper import GoogleMapsScraper
from neosafi_engine.modules.analyzer import DigitalNeedsAnalyzer
from neosafi_engine.modules.scorer import LeadScorer
from neosafi_engine.modules.generator import OfferGenerator
from neosafi_engine.modules.output import OutputManager

# Page Config
st.set_page_config(
    page_title="NeoSafi Engine",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1E88E5;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #424242;
        margin-bottom: 1rem;
    }
    .card {
        background-color: #f9f9f9;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
    }
    .score-high { color: #2e7d32; font-weight: bold; }
    .score-med { color: #f9a825; font-weight: bold; }
    .score-low { color: #c62828; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/null/bullish.png", width=80)
    st.title("NeoSafi Engine")
    st.markdown("---")
    
    st.header("⚙️ Configuration")
    
    # Predefined Lists
    CATEGORIES = [
        # Healthcare
        "Dentist", "Lawyer", "Chiropractor", "Pharmacy",
        # Home Services
        "Plumber", "Electrician", "Car Repair", "HVAC", "Locksmith",
        # Food & Beverage
        "Restaurant", "Coffee Shop", "Bakery", "Bar", "Café", "Pizzeria",
        # Retail
        "Grocery Store", "Convenience Store", "Bookstore", "Clothing Store", "Electronics Store",
        # Fitness & Wellness
        "Gym", "Yoga Studio", "Massage Therapy", "Spa",
        # Beauty & Personal Care
        "Hair Salon", "Barber", "Beauty Salon", "Nail Salon",
        # Professional Services
        "Real Estate Agent", "Accountant", "Consulting", "Marketing Agency",
        # Hospitality & Travel
        "Hotel", "Hostel", "Bed & Breakfast", "Travel Agency",
        # Other
        "Florist", "Veterinary", "Photography", "Event Planning", "Other"
    ]
    
    # Country to City Mapping
    LOCATIONS = {
        "France": ["Paris", "Lyon", "Marseille", "Bordeaux", "Lille", "Toulouse", "Nice", "Nantes", "Strasbourg", "Montpellier"],
        "USA": ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix", "Philadelphia", "San Antonio", "San Diego", "Dallas", "San Jose"],
        "UK": ["London", "Birmingham", "Manchester", "Glasgow", "Leeds", "Liverpool", "Newcastle", "Sheffield", "Bristol", "Edinburgh"],
        "Germany": ["Berlin", "Hamburg", "Munich", "Cologne", "Frankfurt", "Stuttgart", "Düsseldorf", "Dortmund", "Essen", "Leipzig"],
        "Spain": ["Madrid", "Barcelona", "Valencia", "Seville", "Zaragoza", "Málaga", "Murcia", "Palma", "Las Palmas", "Bilbao"],
        "Italy": ["Rome", "Milan", "Naples", "Turin", "Palermo", "Genoa", "Bologna", "Florence", "Bari", "Catania"],
        "Morocco": [
            "Agadir", "Ahfir", "Ain El Aouda", "Ain Harrouda", "Ait Melloul", "Ait Ourir", "Al Hoceima", "Asilah", "Azemmour", "Azrou",
            "Ben Guerir", "Beni Ansar", "Beni Mellal", "Benslimane", "Berkane", "Berrechid", "Bouarfa", "Boujniba", "Bouskoura", "Bouznika",
            "Casablanca", "Chefchaouen", "Chichaoua", "Dakhla", "Dar Bouazza", "Demnate", "Drargua", "El Aioun Sidi Mellouk", "El Hajeb",
            "El Jadida", "El Kelaa des Sraghna", "Errachidia", "Essaouira", "Fes", "Fnideq", "Fquih Ben Salah", "Guelmim", "Guercif",
            "Had Soualem", "Ifrane", "Imzouren", "Inezgane", "Jerada", "Kasba Tadla", "Kelat Mgouna", "Kenitra", "Khemisset", "Khenifra",
            "Khouribga", "Ksar El Kebir", "Laayoune", "Lagouira", "Larache", "Lixus", "Lqoliaa", "Marrakech", "Martil", "Mechra Bel Ksiri",
            "Mediek", "Meknes", "Midelt", "Mirleft", "Missour", "Mohammedia", "Moulay Abdellah", "Moulay Bousselham", "Moulay Idriss Zerhoun",
            "Mrirt", "Nador", "Oualidia", "Ouarzazate", "Ouazzane", "Oued Zem", "Oujda", "Oulad Teima", "Rabat", "Rissani", "Safi", "Sale",
            "Sefrou", "Settat", "Sidi Bennour", "Sidi Ifni", "Sidi Kacem", "Sidi Rahal", "Sidi Slimane", "Sidi Taibi", "Sidi Yahya El Gharb",
            "Skhirat", "Smara", "Souk El Arbaa", "Suq as-Sabt Awlad an-Nama", "Tahla", "Tamesna", "Tangier", "Tan-Tan", "Taounate",
            "Taourirt", "Tarfaya", "Taroudant", "Tata", "Taza", "Temara", "Tetouan", "Tiflet", "Tinghir", "Tiznit", "Youssoufia", "Zagora",
            "Zaio"
        ],
        "Other": []
    }

    # Category Selection
    selected_category = st.selectbox("Business Category", CATEGORIES, index=0)
    if selected_category == "Other":
        category = st.text_input("Enter Custom Category", value="")
    else:
        category = selected_category

    # Location Search Mode
    st.markdown("### 📍 Location Search")
    search_mode = st.radio("Search Mode", ["By City", "By Area (Radius)"], horizontal=True)
    
    city = None
    lat = None
    lng = None
    radius_km = None
    
    if search_mode == "By City":
        # Country Selection
        country_list = list(LOCATIONS.keys())
        selected_country = st.selectbox("Country", country_list, index=0)
        
        if selected_country == "Other":
            country = st.text_input("Enter Custom Country", value="")
            city_options = ["Other"]
        else:
            country = selected_country
            city_options = LOCATIONS[selected_country] + ["Other"]

        # City Selection
        selected_city = st.selectbox("City / Location", city_options, index=0)
        
        if selected_city == "Other":
            city_input = st.text_input("Enter Custom City", value="")
            city = f"{city_input}, {country}" if city_input and country else city_input
        else:
            city = f"{selected_city}, {country}"
    
    else:  # By Area (Radius)
        st.info("💡 Select your location on the map and set a radius to scan a large area around you")
        
        # Predefined location coordinates for major cities
        CITY_COORDS = {
            "Paris, France": (48.8566, 2.3522),
            "London, UK": (51.5074, -0.1278),
            "Berlin, Germany": (52.5200, 13.4050),
            "New York, USA": (40.7128, -74.0060),
            "Los Angeles, USA": (34.0522, -118.2437),
            "Chicago, USA": (41.8781, -87.6298),
            "Madrid, Spain": (40.4168, -3.7038),
            "Barcelona, Spain": (41.3874, 2.1686),
            "Rome, Italy": (41.9028, 12.4964),
            "Milan, Italy": (45.4642, 9.1900),
            "Casablanca, Morocco": (33.5731, -7.5898),
            "Marrakech, Morocco": (31.6295, -8.0088),
            "Fes, Morocco": (33.9716, -5.0075),
            "Tangier, Morocco": (35.7595, -5.8340),
            "Rabat, Morocco": (34.0209, -6.8416),
            "Meknes, Morocco": (33.8869, -5.5564),
            "Agadir, Morocco": (30.4200, -9.5981),
            "Oujda, Morocco": (34.6740, -1.9088),
            "Kenitra, Morocco": (34.2578, -6.5982),
        }
        
        # Location selector
        location_col1, location_col2 = st.columns([2, 1])
        with location_col1:
            selected_location = st.selectbox(
                "Select Initial Location",
                list(CITY_COORDS.keys()),
                index=0
            )
        
        if selected_location in CITY_COORDS:
            lat, lng = CITY_COORDS[selected_location]
        
        with location_col2:
            radius_km = st.number_input("Radius (km)", min_value=1, max_value=50, value=5, step=1)
        
        # Display map
        if lat and lng:
            map_data = pd.DataFrame({
                'lat': [lat],
                'lon': [lng]
            })
            st.map(map_data, zoom=10, width='stretch')
            
            # Display selected area info
            st.caption(f"🎯 Searching: {selected_location} ± {radius_km}km radius")
            city = selected_location

    limit = st.slider("Number of Leads", min_value=1, max_value=20, value=5)
    
    st.markdown("---")
    headless = st.checkbox("Headless Mode", value=True, help="Hide browser window during scraping")
    
    st.markdown("---")
    st.markdown("### � Google Maps API Configuration")
    google_api_key = st.text_input(
        "Google Maps API Key (optional for real data)",
        type="password",
        help="Leave empty to use simulation mode. Get a free API key at https://console.cloud.google.com/"
    )
    
    st.markdown("---")
    st.markdown("### �📊 Status")
    status_placeholder = st.empty()
    
    run_btn = st.button("🚀 Launch Prospecting", type="primary", width='stretch')

# Main Content
st.markdown('<div class="main-header">🚀 NeoSafi Local Business Lead Engine</div>', unsafe_allow_html=True)
st.markdown("Generate qualified B2B leads, analyze their digital presence, and create personalized outreach campaigns automatically.")

if run_btn:
    if not category or not city:
        st.error("Please enter both a Category and a City.")
    else:
        # Initialize Modules
        scraper = GoogleMapsScraper(headless=headless, google_api_key=google_api_key)
        analyzer = DigitalNeedsAnalyzer()
        scorer = LeadScorer()
        generator = OfferGenerator()
        output_manager = OutputManager(output_dir="neosafi_engine/data")
        
        # Progress Tracking
        progress_bar = st.progress(0)
        status_placeholder.info("Starting scraping process...")
        
        try:
            # 1. Scrape
            with st.spinner(f"Scraping {limit} {category} businesses in {city}..."):
                if search_mode == "By Area (Radius)" and lat and lng and radius_km:
                    leads = scraper.scrape_radius(category, lat, lng, radius_km, limit)
                else:
                    leads = scraper.scrape(category, city, limit)
            
            progress_bar.progress(30)
            status_placeholder.info(f"Found {len(leads)} leads. Analyzing...")
            
            processed_leads = []
            
            # Process Loop
            for i, lead in enumerate(leads):
                # 2. Analyze
                needs = analyzer.analyze(lead)
                lead['needs_profile'] = needs

                # 3. Score
                score = scorer.calculate_score(lead, needs)
                lead['priority_score'] = score

                # 4. Generate
                offer = generator.generate_offer(lead, needs)
                lead['offer'] = offer

                # Vérification anti-doublon (nom + adresse)
                is_duplicate = any(
                    l.get('name', '').strip().lower() == lead.get('name', '').strip().lower() and
                    l.get('address', '').strip().lower() == lead.get('address', '').strip().lower()
                    for l in processed_leads
                )
                if not is_duplicate:
                    processed_leads.append(lead)

                # Update progress
                current_progress = 30 + int((i + 1) / len(leads) * 60)
                progress_bar.progress(current_progress)
            
            # Sort
            processed_leads.sort(key=lambda x: x['priority_score'], reverse=True)
            progress_bar.progress(100)
            status_placeholder.success("Processing Complete!")
            
            # Save Results
            safe_city = city.replace('"', '').replace("'", "")
            safe_category = category.replace('"', '').replace("'", "")
            csv_filename = f"leads_{safe_city}_{safe_category}.csv"
            json_filename = f"leads_{safe_city}_{safe_category}.json"
            summary_filename = f"summary_{safe_city}_{safe_category}.txt"
            
            output_manager.save_leads(processed_leads, filename=csv_filename)
            output_manager.save_json(processed_leads, filename=json_filename)
            output_manager.save_summary(processed_leads, filename=summary_filename)
            
            # --- DISPLAY RESULTS ---
            
            # Metrics
            col1, col2, col3 = st.columns(3)
            avg_score = sum(l['priority_score'] for l in processed_leads) / len(processed_leads) if processed_leads else 0
            
            col1.metric("Total Leads", len(processed_leads))
            col2.metric("Avg Priority Score", f"{avg_score:.1f}")
            col3.metric("Top Lead Score", processed_leads[0]['priority_score'] if processed_leads else 0)
            
            st.markdown("---")
            
            # Data Table
            st.subheader("📋 Lead Overview")
            
            # Create a simplified dataframe for display
            df_data = []
            for l in processed_leads:
                df_data.append({
                    "Name": l['name'],
                    "Score": l['priority_score'],
                    "Rating": l['rating'],
                    "Reviews": l['reviews'],
                    "Website": l['website'],
                    "Phone": l['phone'],
                    "Email": l.get('email', 'N/A'),
                    "Social Media": l.get('social_media', 'N/A'),
                    "Needs": ", ".join([k for k, v in l['needs_profile'].items() if v])
                })
            
            df = pd.DataFrame(df_data)
            st.dataframe(df, width='stretch')
            
            # Detailed View
            st.subheader("🔍 Detailed Analysis & Outreach")
            
            for lead in processed_leads:
                score_color = "score-high" if lead['priority_score'] >= 70 else "score-med" if lead['priority_score'] >= 40 else "score-low"
                
                with st.expander(f"**{lead['name']}** - Score: :{score_color.split('-')[1]}_circle: {lead['priority_score']}"):
                    c1, c2 = st.columns([1, 2])
                    
                    with c1:
                        st.markdown("#### Business Info")
                        st.write(f"📍 **Address:** {lead['address']}")
                        st.write(f"📞 **Phone:** {lead['phone']}")
                        st.write(f"⭐ **Rating:** {lead['rating']} ({lead['reviews']} reviews)")
                        if lead['website']:
                            st.write(f"🌐 **Website:** [{lead['website']}]({lead['website']})")
                        else:
                            st.write("🌐 **Website:** ❌ None")
                            
                        st.markdown("#### Detected Needs")
                        for need, detected in lead['needs_profile'].items():
                            if detected:
                                st.markdown(f"- 🔴 **{need.replace('_', ' ').title()}**")
                    
                    with c2:
                        st.markdown("#### 📧 Generated Email")
                        # Clé unique pour chaque lead (nom + adresse hashée)
                        import hashlib
                        unique_key = f"{lead['name']}|{lead.get('address','')}"
                        key_hash = hashlib.md5(unique_key.encode('utf-8')).hexdigest()
                        st.text_area(
                            "Email Subject: Partnership Opportunity",
                            value=lead['offer']['email'],
                            height=200,
                            key=f"email_{key_hash}"
                        )
                        
                        st.markdown("#### 💬 WhatsApp Message")
                        st.code(lead['offer']['whatsapp'], language="text")
                        
                        st.markdown("#### 📞 Call Script Hook")
                        st.info(lead['offer']['call_script'].split('\n')[1]) # Show just the hook
            
            # Downloads
            st.markdown("---")
            st.subheader("💾 Export Data")
            
            col_csv, col_json, col_summary = st.columns(3)
            
            with col_csv:
                with open(os.path.join("neosafi_engine/data", csv_filename), "rb") as f:
                    st.download_button("📊 Download CSV", f, file_name=csv_filename, mime="text/csv")
                
            with col_json:
                with open(os.path.join("neosafi_engine/data", json_filename), "rb") as f:
                    st.download_button("🔗 Download JSON", f, file_name=json_filename, mime="application/json")
            
            with col_summary:
                with open(os.path.join("neosafi_engine/data", summary_filename), "rb") as f:
                    st.download_button("📄 Download Summary", f, file_name=summary_filename, mime="text/plain")
                
        except Exception as e:
            st.error(f"An error occurred: {e}")
            logger.error(e, exc_info=True)

else:
    st.info("👈 Configure your search in the sidebar and click 'Launch Prospecting' to begin.")
    
    # Demo / Placeholder
    st.markdown("### How it works")
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown("#### 1. Scrape")
    c1.caption("Finds businesses on Google Maps")
    c2.markdown("#### 2. Analyze")
    c2.caption("Checks website, SSL, speed, reviews")
    c3.markdown("#### 3. Score")
    c3.caption("Calculates lead quality (0-100)")
    c4.markdown("#### 4. Generate")
    c4.caption("Writes custom emails & scripts")
