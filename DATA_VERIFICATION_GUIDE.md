# Data Verification & Multi-Source Scraping Guide

## Overview

NeoSafi Engine now includes **enhanced data verification** and scraping from **5 trusted sources** to ensure data authenticity and quality.

## Supported Data Sources

### 1. **OpenStreetMap** (Most Reliable)
- ✅ Free, no blocking
- ✅ Covers worldwide locations
- ✅ High accuracy for business locations
- ✅ Used for address verification
- **Priority**: FIRST

### 2. **Google Maps Web Scraping**
- ✅ Real-time business data
- ✅ Ratings and reviews
- ✅ Contact information
- ⚠️ May timeout on some systems
- **Priority**: SECOND

### 3. **Yelp**
- ✅ Business reviews and ratings
- ✅ Verified customer feedback
- ✅ Contact details
- ⚠️ IP rate limiting possible
- **Priority**: THIRD

### 4. **LinkedIn**
- ✅ Company verified data
- ✅ Professional contacts
- ✅ Business descriptions
- ✅ Authentic profiles
- **Priority**: FOURTH

### 5. **Instagram**
- ✅ Business profiles
- ✅ Social media verification
- ✅ Direct business contact
- ✅ Modern business presence
- **Priority**: FIFTH

## Data Validation System

### Validation Layers

```
┌─────────────────────────────────────────────┐
│     Raw Data from Multiple Sources          │
├─────────────────────────────────────────────┤
│  1. SOURCE VERIFICATION                     │
│     - Check data origin (trusted/untrusted) │
│     - Verify source reliability             │
├─────────────────────────────────────────────┤
│  2. FORMAT VALIDATION                       │
│     - Phone format validation               │
│     - Email format validation               │
│     - URL validation                        │
│     - Rating range (0-5)                    │
├─────────────────────────────────────────────┤
│  3. MOCK DATA DETECTION                     │
│     - Check for placeholder patterns        │
│     - Detect synthetic data indicators      │
│     - Verify realistic information          │
├─────────────────────────────────────────────┤
│  4. CONSISTENCY CHECKS                      │
│     - Rating vs review count correlation    │
│     - Address completeness                  │
│     - Contact info cross-validation         │
├─────────────────────────────────────────────┤
│  5. QUALITY SCORING                         │
│     - Calculate confidence score (0-1)      │
│     - Flag low-quality leads                │
│     - Mark verified sources                 │
├─────────────────────────────────────────────┤
│   Validated Data with Quality Score         │
│   (is_real_data: True/False)                │
└─────────────────────────────────────────────┘
```

### Quality Score Calculation

```python
validation_score = 1.0

# Source reliability (0.3 - 1.0)
- Mock Data: 0.3
- Instagram/LinkedIn: 0.8
- Maps/Yelp/OSM: 1.0

# Verified badge (+10%)
if verified:
    validation_score *= 1.1

# Contact completeness (0.7 - 1.0)
contact_fields = phone + email + website
contact_score = len(contact_fields) / 3
validation_score *= (0.7 + 0.3 * contact_score)

# Final: validation_score > 0.5 = Real Data ✓
```

## Usage Examples

### Basic Scraping with Validation

```python
from neosafi_engine.modules.scraper import GoogleMapsScraper

# Initialize scraper
scraper = GoogleMapsScraper(
    real_data_only=False,  # Allow mock data fallback
)

# Scrape businesses
leads = scraper.scrape(
    category="Dentist",
    city="Paris, France",
    limit=10
)

# Validate leads
validated_leads = scraper.validate_leads(leads)

# Check validation scores
for lead in validated_leads:
    print(f"{lead['name']}: {lead['validation_score']} - Real: {lead['is_real_data']}")
```

### Real Data Only Mode

```python
# Only accept real scraped data, no mock fallback
scraper = GoogleMapsScraper(real_data_only=True)

leads = scraper.scrape(
    category="Restaurant",
    city="Lyon, France",
    limit=5
)

# If no real data available, returns empty list
if not leads:
    print("No real data sources available")
```

### Multi-Source Results

```python
# Scraper automatically tries sources in priority order
results = scraper.scrape("Coffee Shop", "Berlin, Germany", limit=20)

# Results will include data from:
# - OpenStreetMap (primary)
# - Google Maps (if OSM insufficient)
# - Yelp (alternative coverage)
# - LinkedIn (for B2B context)
# - Instagram (for social verification)
```

## Data Fields

### Standard Lead Object

```python
{
    "name": "Business Name",
    "category": "Dentist",
    "address": "123 Main St, Paris",
    "phone": "+33123456789",
    "email": "contact@business.com",
    "website": "https://example.com",
    "rating": 4.5,
    "reviews": 42,
    "source": "Google Maps",          # Data origin
    "verified": True,                 # Source verification
    "is_real_data": True,             # Validated as real
    "validation_score": 0.92,         # Quality metric (0-1)
    "social_media": "https://...",    # LinkedIn/Instagram profile
    "scraped_at": "2025-12-21 10:30:00"
}
```

## Validation Status Examples

### ✅ HIGH CONFIDENCE (0.85 - 1.0)

```python
{
    "name": "Clinique Dentaire Paris",
    "source": "Google Maps",
    "verified": True,
    "phone": "+33123456789",
    "email": "contact@dentiste.fr",
    "website": "https://dentiste-paris.fr",
    "rating": 4.8,
    "reviews": 156,
    "validation_score": 0.95,
    "is_real_data": True
}
```

### ⚠️ MEDIUM CONFIDENCE (0.50 - 0.84)

```python
{
    "name": "LinkedIn Business Profile",
    "source": "LinkedIn",
    "verified": True,
    "phone": None,  # Missing direct contact
    "email": "info@company.fr",
    "website": "https://linkedin.com/company/...",
    "rating": None,
    "reviews": None,
    "validation_score": 0.72,
    "is_real_data": True
}
```

### ❌ LOW CONFIDENCE (< 0.50)

```python
{
    "name": "Test Business",  # Mock indicator detected
    "source": "Mock Data",
    "verified": False,
    "phone": "+33999999999",  # Generic pattern
    "email": None,
    "website": None,
    "rating": 0,
    "reviews": 0,
    "validation_score": 0.32,
    "is_real_data": False
}
```

## Advanced Usage

### Filter by Validation Score

```python
from neosafi_engine.modules.scraper import GoogleMapsScraper

scraper = GoogleMapsScraper()
all_leads = scraper.scrape("Restaurant", "Paris", limit=20)
validated = scraper.validate_leads(all_leads)

# Only high-confidence leads
high_confidence = [
    lead for lead in validated 
    if lead['validation_score'] > 0.8
]

# Medium confidence (for analysis)
medium_confidence = [
    lead for lead in validated 
    if 0.5 <= lead['validation_score'] <= 0.8
]
```

### Source-Specific Filtering

```python
# Get only LinkedIn verified businesses
linkedin_leads = [
    lead for lead in validated 
    if lead['source'] == 'LinkedIn' and lead['verified']
]

# Mix trusted sources
trusted_sources = ['Google Maps', 'Yelp', 'OpenStreetMap']
trusted_leads = [
    lead for lead in validated 
    if lead['source'] in trusted_sources
]
```

### Multi-Location Analysis

```python
locations = [
    "Paris, France",
    "Lyon, France",
    "Marseille, France"
]

all_results = []
for location in locations:
    leads = scraper.scrape("Dentist", location, limit=5)
    validated = scraper.validate_leads(leads)
    all_results.extend(validated)

# Combine and deduplicate
unique_businesses = {
    lead['name']: lead 
    for lead in all_results
}.values()
```

## Mock Data Detection

### Patterns Detected

- ❌ Names starting with: `test`, `demo`, `example`, `fake`, `mock`, `sample`
- ❌ Placeholder patterns: `lorem`, `ipsum`, `placeholder`, `unknown`
- ❌ Generic names: `Business`, `Service`, `Company #1`
- ❌ Generic emails: `test@example.com`, `admin@test.com`
- ❌ All zeros: `+33000000000`, rating `0` with `0` reviews
- ❌ Incomplete data: Missing name, address, category

### Example Detection

```python
# ✅ REAL - Detected as authentic
{
    "name": "Clinique Dentaire du Centre",
    "address": "42 Rue Saint-Antoine, Paris 75004",
    "phone": "+33142780051",
    "rating": 4.7,
    "reviews": 234
}

# ❌ FAKE - Detected as mock
{
    "name": "Test Dentist Demo 1",
    "address": "Unknown",
    "phone": "+33000000000",
    "rating": 0,
    "reviews": 0
}
```

## API Integration

### In Streamlit App

```python
import streamlit as st
from neosafi_engine.modules.scraper import GoogleMapsScraper

# Initialize
scraper = GoogleMapsScraper(real_data_only=st.toggle("Real data only"))

# Scrape
if st.button("Search"):
    leads = scraper.scrape(category, city, limit)
    validated = scraper.validate_leads(leads)
    
    # Display validation status
    st.metric("High Confidence", 
              sum(1 for l in validated if l['validation_score'] > 0.8))
    st.metric("Real Data", 
              sum(1 for l in validated if l['is_real_data']))
    
    # Show results with confidence indicators
    for lead in validated:
        confidence = "🟢" if lead['validation_score'] > 0.8 else "🟡"
        st.write(f"{confidence} {lead['name']} - {lead['validation_score']:.0%}")
```

### REST API

```python
# GET /api/search?category=Dentist&city=Paris&validate=true
{
    "leads": [...],
    "stats": {
        "total": 10,
        "real_data": 8,
        "avg_validation_score": 0.84,
        "sources": {
            "Google Maps": 5,
            "Yelp": 3,
            "LinkedIn": 2
        }
    }
}
```

## Troubleshooting

### "All real data sources failed"

**Cause**: Network issues, rate limiting, or API changes
**Solution**: 
- Check internet connection
- Use real_data_only=False to allow mock data
- Try specific source manually
- Wait before retrying (rate limit)

### "Yelp blocking automated requests (403)"

**Cause**: IP-based rate limiting on Yelp
**Solution**:
- Wait 15+ minutes before retrying
- Switch data sources (will auto-fallback)
- Use real_data_only=False

### Low validation scores across all results

**Cause**: Data source limitations or mock data fallback
**Solution**:
- Check source availability
- Verify category/location spelling
- Try different locations
- Review mock data detection rules

## Best Practices

1. **Always validate data** - Use `validate_leads()` on all results
2. **Check confidence scores** - Filter by `validation_score > 0.8` for critical work
3. **Use multiple sources** - Scraper auto-tries 5 sources, provides best match
4. **Handle rate limiting** - Implement exponential backoff for retries
5. **Verify social media** - Instagram/LinkedIn good for brand/trust checks
6. **Mix validation methods** - Combine score + source + contact completeness
7. **Monitor data quality** - Log validation_score distribution over time
8. **Update patterns** - Add new mock data patterns as discovered

## Summary

✅ **Multi-source scraping**: 5 trusted sources (OSM, Google, Yelp, LinkedIn, Instagram)
✅ **Data validation**: 5-layer verification system
✅ **Quality scoring**: Automatic confidence calculation
✅ **Real data detection**: Mock data filtering with pattern recognition
✅ **Fallback handling**: Graceful degradation when sources unavailable
✅ **API-ready**: Fully typed and documented

Your data is now **verified and authentic**! 🎉
