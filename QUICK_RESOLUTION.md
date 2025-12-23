# Simplified Real Data Strategy

## Problem Solved ✅

**Before**: Yelp 403 blocking on all 5 retries, OpenStreetMap timeouts, falling back to mock data
**After**: 
1. ✅ Try Local Database first (cached real data from OpenStreetMap)
2. ✅ Try OpenStreetMap (optimized queries)
3. ✅ Try Google Maps (if available)
4. ✅ Fall back to realistic mock data (only if needed)
5. ✅ Cache everything for future requests

## New Strategy

### Data Source Priority

```
Request for "Dentist" in "Paris"
    ↓
1️⃣ [Local Database] 
   (Previously scraped real data, cached 24 hours)
   ✓ SUCCESS → Return in 0.1 seconds ⚡
    ↓ (if miss)
2️⃣ [OpenStreetMap]
   (Free, reliable, open data)
   ✓ SUCCESS → Cache to local database → Return ✓
    ↓ (if timeout)
3️⃣ [Google Maps]
   (Playwright-based, more accurate)
   ✓ SUCCESS → Cache to local database → Return ✓
    ↓ (if fail)
4️⃣ [Realistic Mock Data]
   (Location-aware generation)
   ✓ Always works → Good for testing
```

### What Removed ❌

- **Yelp** - Persistent 403 blocking, too unreliable
- **LinkedIn** - DNS failures, network instability
- **Instagram** - No real data, blocks easily

### What Improved ✅

1. **Local Database** - 24-hour cache of real data
2. **OpenStreetMap** - Optimized queries, better error handling
3. **Mock Data** - Still available as fallback, good for testing
4. **Caching** - Multi-layer (response cache + local database)

## Usage

### Get Data (Auto-Smart Fallback)

```python
from neosafi_engine.modules.scraper import GoogleMapsScraper

scraper = GoogleMapsScraper()

# First request: Try OSM, cache results
leads = scraper.scrape("Dentist", "Paris, France", limit=10)
# Time: 30-60 seconds (network)

# Second request (same query): Uses local database cache
leads = scraper.scrape("Dentist", "Paris, France", limit=10)
# Time: 0.1 seconds ⚡ (local cache)

# Third request (different city): Try OSM, cache new results
leads = scraper.scrape("Dentist", "Lyon, France", limit=10)
# Time: 30-60 seconds (network, new query)

# Fourth request (same as third): Uses cache
leads = scraper.scrape("Dentist", "Lyon, France", limit=10)
# Time: 0.1 seconds ⚡ (local cache)
```

### Cache Flow

```
data/
  .cache/
    a1b2c3d4e5f6g7h8.json        # Response cache (1 hour TTL)
    db_f9e8d7c6b5a4321.json      # Local database (24 hour TTL)
    db_1a2b3c4d5e6f7g8.json      # Local database (24 hour TTL)
    ...
```

### Check Cache Status

```python
scraper = GoogleMapsScraper()
print(f"Cache directory: {scraper.cache_dir}")
print(f"Local database files: {list(scraper.cache_dir.glob('db_*.json'))}")

# List what's cached
from pathlib import Path
for db_file in scraper.cache_dir.glob('db_*.json'):
    print(f"Cached: {db_file.name}")
```

### Clear Cache (If Needed)

```python
import shutil
scraper = GoogleMapsScraper()
shutil.rmtree(scraper.cache_dir)
scraper.cache_dir.mkdir(parents=True, exist_ok=True)
print("Cache cleared!")
```

## Real-World Scenarios

### Scenario 1: First Time Searching
```python
# First search for "Plumber" in "Rabat, Morocco"
leads = scraper.scrape("Plumber", "Rabat, Morocco", limit=5)

Flow:
1. Check local database → Miss
2. Try OpenStreetMap → Success ✓
3. Get 5 results
4. Save to local database
5. Return results (60 seconds)
```

### Scenario 2: Same Search Again
```python
# Same search 5 minutes later
leads = scraper.scrape("Plumber", "Rabat, Morocco", limit=5)

Flow:
1. Check local database → HIT! ✓
2. Return cached results (0.1 seconds) ⚡
3. Skip OSM request (network saved!)
```

### Scenario 3: OSM Timeout - Fallback to Mock
```python
# New search that times out
leads = scraper.scrape("Lawyer", "New City", limit=5)

Flow:
1. Check local database → Miss
2. Try OpenStreetMap → Timeout (network issue)
3. Try Google Maps → Not available (Windows)
4. Generate realistic mock data ✓
5. Return mock results (instant)
6. Not saved to database (mock data only)
```

### Scenario 4: Mixed Results
```python
# Batch scraping multiple categories
categories = ["Dentist", "Plumber", "Restaurant"]
for category in categories:
    leads = scraper.scrape(category, "Paris, France", limit=5)

Flow per category:
1. Dentist - Hit local cache (0.1s) ⚡
2. Plumber - Hit local cache (0.1s) ⚡
3. Restaurant - Hit local cache (0.1s) ⚡
Total time: 0.3 seconds for all 3!
```

## Performance Metrics

### Without Cache
- First request: 60 seconds (OSM lookup + scraping)
- Repeated request: 60 seconds (same network lookup)
- 100 requests: 100 minutes ❌

### With Local Database
- First request: 60 seconds (OSM lookup, save to cache)
- Repeated requests: 0.1 seconds each (local cache)
- 100 requests: 61 seconds (1 real + 99 cached) ✅✅✅

## Data Accuracy

### Local Database Results
- **Source**: OpenStreetMap or Google Maps
- **Freshness**: 24 hours
- **Accuracy**: High (real business data)
- **Format**: Same as live results

### Mock Data Results
- **Source**: Generated based on location
- **Freshness**: Instant
- **Accuracy**: Medium (realistic for testing)
- **Format**: Compatible with real results

### Mixed Results (If You Get Some Real + Mock)
```python
for lead in leads:
    if lead['source'] == 'Mock Data':
        print(f"⚠️ {lead['name']} - Generated (no real data available)")
    elif lead['source'] == 'OpenStreetMap':
        print(f"✅ {lead['name']} - Real OpenStreetMap data")
    elif lead['source'] == 'Google Maps':
        print(f"✅ {lead['name']} - Real Google Maps data")
```

## Database Schema

### Local Database File Format
```json
{
  "category": "Dentist",
  "city": "Paris, France",
  "timestamp": "2025-12-21T15:30:00.000000",
  "results": [
    {
      "name": "Clinique Dentaire du Centre",
      "category": "Dentist",
      "address": "42 Rue Saint-Antoine, Paris 75004",
      "phone": "+33142780051",
      "website": "https://example.com",
      "rating": 4.7,
      "reviews": 234,
      "source": "OpenStreetMap",
      "scraped_at": "2025-12-21T15:30:00"
    },
    ...
  ]
}
```

## TTL (Time-To-Live)

### Response Cache
- **Duration**: 1 hour
- **File**: `data/.cache/a1b2c3d4e5f6.json`
- **Cleared**: Automatically after 1 hour

### Local Database
- **Duration**: 24 hours
- **File**: `data/.cache/db_f9e8d7c6b5a.json`
- **Cleared**: Automatically after 24 hours
- **Reason**: Business info doesn't change rapidly

## Troubleshooting

### Getting Only Mock Data?
```python
# Check if local database has real data
import json
from pathlib import Path

cache_dir = Path("data/.cache")
for db_file in cache_dir.glob("db_*.json"):
    data = json.load(open(db_file))
    real_count = sum(1 for r in data['results'] if 'Mock' not in r['source'])
    print(f"{db_file.name}: {real_count} real, {len(data['results'])-real_count} mock")
```

### Cache Not Working?
```python
# Check cache directory
import os
cache_dir = Path("data/.cache")
if not cache_dir.exists():
    cache_dir.mkdir(parents=True, exist_ok=True)
    print("Created cache directory")

# Check permissions
if not os.access(cache_dir, os.W_OK):
    print("Warning: No write permission to cache")
```

### Want Fresh Data?
```python
# Clear local database to force re-fetch
scraper.cache_dir.glob("db_*.json")  # List all DB files
# Delete the specific db_*.json file you want to refresh
# Next scrape will fetch fresh from OSM
```

## Best Practices

1. **Use for Development**
   ```python
   # Cache works automatically
   scraper = GoogleMapsScraper()
   # First run: Real data from OSM (60s)
   # Later runs: Cached data (0.1s) ⚡
   ```

2. **Use for Production**
   ```python
   # Pre-populate cache with common searches
   locations = ["Paris", "Lyon", "Marseille"]
   for loc in locations:
       scraper.scrape("Dentist", loc, limit=20)  # Caches all
   # Later requests use cache instantly
   ```

3. **Use for Testing**
   ```python
   # Mix of real and mock data available
   leads = scraper.scrape("Category", "Location", limit=100)
   # Will use cache + mock fallback as needed
   ```

4. **Batch Operations**
   ```python
   # Scrape many categories for same location
   categories = ["Dentist", "Plumber", "Restaurant", ...]
   for cat in categories:
       leads = scraper.scrape(cat, "Paris", limit=5)
       # Each one caches instantly ⚡
   ```

## Summary

✅ **Smart Fallback** - Local DB → OSM → Google Maps → Mock Data
✅ **24-hour Cache** - Real data stored locally
✅ **Fast Retrieval** - Cached results in 0.1 seconds
✅ **No Blocking** - Removed Yelp/LinkedIn/Instagram
✅ **Always Works** - Mock data fallback for reliability
✅ **Automatic Saving** - Real data cached automatically
✅ **Network Efficient** - Minimal external requests

**You now have fast, reliable data access even in low-network environments!** 🚀
