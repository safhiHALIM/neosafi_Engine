/**
 * Advanced Search & Scraping Enhancement Documentation
 * TypeScript Integration for NeoSafi Engine
 */

# TypeScript Search & Scraping Enhancements

## Overview
Complete TypeScript implementation for search and data scraping functionality with advanced filtering, sorting, and export capabilities.

## Architecture

### 1. Frontend TypeScript Stack

#### Core Components
```
frontend/
├── src/
│   ├── types/
│   │   └── api.ts              # 11 type interfaces for API contract
│   ├── services/
│   │   └── apiService.ts       # 8+ type-safe API methods
│   ├── hooks/
│   │   ├── useSearch.ts        # Advanced search with filters
│   │   └── useLeads.ts         # Lead data management
│   ├── components/
│   │   └── AdvancedSearch.tsx  # Full-featured search UI
│   ├── utils/
│   │   └── dataTransform.ts    # 20+ data transformation utilities
│   ├── App.tsx                 # Main component (TypeScript)
│   └── main.tsx                # Entry point (TypeScript)
└── tsconfig.json               # TypeScript configuration
```

### 2. Type Safety System

All API interactions are fully typed:

```typescript
// Request types
interface RunRequest {
  category: string;
  location: string;
  real_data_only?: boolean;
  validation_enabled?: boolean;
}

// Response types
interface RunResponse {
  leads: Lead[];
  metadata?: ResponseMetadata;
  success: boolean;
  error?: string;
}

// Lead data type
interface Lead {
  name: string;
  category?: string;
  location?: string;
  address?: string;
  phone?: string;
  website?: string;
  rating?: number;
  reviews?: number | null;
  source?: string;
  is_real_data?: boolean;
  validation_score?: number;
}
```

### 3. Advanced Search Features

#### Multi-Field Search
```typescript
const { searchQuery, setSearchQuery, leads } = useSearch(allLeads);

// Searches across:
- Business name
- Category
- Address
- Location
- Source
- Phone number
- Website
```

#### Advanced Filtering
```typescript
const { filters, setFilters } = useSearch(allLeads);

// Available filters:
- minRating: number (0-5)
- minReviews: number
- qualityScoreMin: number (0-1)
- hasWebsite: boolean
- hasPhone: boolean
- realDataOnly: boolean
```

#### Dynamic Sorting
```typescript
const { setSortField } = useSearch(allLeads);

// Sort by:
- priority_score (calculated)
- name
- rating
- reviews
- validation_score
- location
- category
- source
```

#### Live Statistics
```typescript
const { statistics } = useSearch(allLeads);

// Returns:
- total: number of leads
- realDataPercentage: % of real data
- averageRating: mean rating
- averageQualityScore: mean quality
- sourceDistribution: leads per source
- categoryDistribution: leads per category
```

### 4. Data Transformation Utilities

#### Formatting Functions
```typescript
// Format lead for display
formatLead(lead: Lead): Partial<Lead>

// Format phone number
formatPhoneNumber(phone: string): string
// +1 (555) 123-4567

// Extract domain from URL
extractDomain(url: string): string
// "google.com" from "https://www.google.com"

// Calculate priority score
calculatePriorityScore(lead: Lead): number
// 0-100 based on rating, reviews, validation, real data
```

#### Grouping Functions
```typescript
// Group by category
groupByCategory(leads): Record<string, Lead[]>
// { "Dentist": [...], "Restaurant": [...] }

// Group by location
groupByLocation(leads): Record<string, Lead[]>
// { "Paris": [...], "Berlin": [...] }

// Group by source
groupBySource(leads): Record<string, Lead[]>
// { "OpenStreetMap": [...], "Yelp": [...] }
```

#### Filtering Functions
```typescript
// Filter by quality score
filterByQualityScore(leads, 0.7): Lead[]

// Filter real data only
filterRealDataOnly(leads): Lead[]

// Filter with website
filterWithWebsite(leads): Lead[]

// Filter with phone
filterWithPhone(leads): Lead[]

// Filter by rating
filterByRating(leads, 3.5): Lead[]

// Filter by review count
filterByReviewCount(leads, 10): Lead[]
```

#### Export Functions
```typescript
// Generate CSV
generateCSV(leads): string
// Returns CSV string ready to download

// Generate JSON
generateJSON(leads): string
// Returns formatted JSON

// Paginate
paginateLeads(leads, page, pageSize): PaginationResult
// { items, total, page, hasMore }

// Merge and deduplicate
mergeLeads(arrays: Lead[][]): Lead[]
// Combines multiple arrays, removes duplicates

// Generate summary
generateSummary(leads): ValidationReport
// Returns statistics and metrics
```

## Implementation Examples

### Example 1: Search with Filters
```typescript
import { useSearch } from '@/hooks/useSearch';

function SearchPage() {
  const leads = fetchLeads(); // From API
  
  const {
    leads: filtered,
    searchQuery,
    setSearchQuery,
    filters,
    setFilters,
    statistics
  } = useSearch(leads);

  const handleSearch = (query: string) => {
    setSearchQuery(query); // Debounced automatically
  };

  const handleFilter = () => {
    setFilters({
      minRating: 4.0,
      realDataOnly: true,
      hasWebsite: true
    });
  };

  return (
    <div>
      <input 
        value={searchQuery}
        onChange={(e) => handleSearch(e.target.value)}
        placeholder="Search..."
      />
      
      <button onClick={handleFilter}>Apply Filters</button>
      
      <p>Found {filtered.length} results</p>
      <p>Real data: {statistics.realDataPercentage.toFixed(0)}%</p>
      
      {filtered.map(lead => (
        <LeadCard key={lead.name} lead={lead} />
      ))}
    </div>
  );
}
```

### Example 2: Export with Transformation
```typescript
import { apiService } from '@/services/apiService';
import { generateCSV, calculateQualityMetrics } from '@/utils/dataTransform';

async function exportResults() {
  // Fetch leads
  const result = await apiService.runEngine({
    category: 'Dentist',
    location: 'Paris',
    real_data_only: true
  });

  // Transform and export
  const csv = apiService.exportToCSV(result.leads);
  const metrics = calculateQualityMetrics(result.leads);

  // Create download
  const element = document.createElement('a');
  element.setAttribute('href', `data:text/csv;charset=utf-8,${encodeURIComponent(csv)}`);
  element.setAttribute('download', 'leads.csv');
  element.click();

  // Log statistics
  console.log(`Exported ${metrics.totalLeads} leads`);
  console.log(`Real data: ${metrics.realDataPercentage.toFixed(1)}%`);
}
```

### Example 3: Advanced Data Pipeline
```typescript
import * as dataUtils from '@/utils/dataTransform';

async function processLeads() {
  // 1. Fetch
  const leads = await fetchFromAPI();

  // 2. Filter
  const realLeads = dataUtils.filterRealDataOnly(leads);
  const qualityLeads = dataUtils.filterByQualityScore(realLeads, 0.8);

  // 3. Sort
  const sorted = dataUtils.sortLeads(qualityLeads, 'priority_score', false);

  // 4. Group
  const byCategory = dataUtils.groupByCategory(sorted);

  // 5. Paginate
  const page1 = dataUtils.paginateLeads(sorted, 1, 10);

  // 6. Generate report
  const report = dataUtils.generateSummary(sorted);

  // 7. Export
  const csv = dataUtils.generateCSV(page1.items);
  const json = dataUtils.generateJSON(page1.items);

  return { report, csv, json };
}
```

## API Integration

The TypeScript layer communicates with the Python backend:

### Backend Endpoints
```
POST /api/run
- Input: { category, location, real_data_only?, validation_enabled? }
- Output: { leads[], metadata }

POST /api/validate
- Input: { leads[] }
- Output: { validation_report }

GET /api/stats
- Output: { statistics }
```

### Response Processing
```typescript
// Raw response from backend
{
  "leads": [
    {
      "name": "Business Name",
      "rating": 4.5,
      "is_real_data": true,
      "validation_score": 0.95
    }
  ]
}

// Typed by TypeScript
const result: RunResponse = response;
const leads: Lead[] = result.leads;

// Can safely access properties
leads.forEach(lead => {
  console.log(lead.name);        // ✓ string
  console.log(lead.rating);      // ✓ number | undefined
  console.log(lead.is_real_data); // ✓ boolean | undefined
});
```

## Performance Optimizations

### 1. Search Debouncing
```typescript
// useSearch hook debounces automatically (300ms)
// Prevents excessive re-renders
setSearchQuery("Paris"); // Debounced
```

### 2. Client-Side Filtering
```typescript
// No API calls for filtering
// All filtering happens locally
filterByQualityScore(leads, 0.7);
```

### 3. Request Deduplication
```typescript
// useLeads hook prevents duplicate API calls
// Caches results
const { fetchLeads } = useLeads();
fetchLeads(); // Cached on second call
```

### 4. Memory Management
```typescript
// useLeads cleans up on unmount
// Prevents memory leaks
// Proper error handling
```

## Testing

### Unit Test Example
```typescript
import { filterByQualityScore, sortLeads } from '@/utils/dataTransform';

describe('dataTransform', () => {
  const leads: Lead[] = [
    { name: 'A', validation_score: 0.9 },
    { name: 'B', validation_score: 0.7 },
    { name: 'C', validation_score: 0.5 }
  ];

  test('filters by quality score', () => {
    const result = filterByQualityScore(leads, 0.8);
    expect(result).toHaveLength(1);
    expect(result[0].name).toBe('A');
  });

  test('sorts correctly', () => {
    const result = sortLeads(leads, 'name', true);
    expect(result[0].name).toBe('A');
    expect(result[2].name).toBe('C');
  });
});
```

## Deployment Considerations

### Build Process
```bash
npm run build
# Compiles TypeScript to JavaScript
# Bundles with Vite
# Output in dist/
```

### Environment Variables
```
VITE_API_URL=http://localhost:8000/api
VITE_API_TIMEOUT=30000
```

### Browser Support
- Modern browsers (ES2020+)
- Chrome 100+
- Firefox 100+
- Safari 15+
- Edge 100+

## Future Enhancements

1. **Advanced Analytics**
   - Lead conversion tracking
   - Performance metrics
   - A/B testing

2. **Real-Time Updates**
   - WebSocket integration
   - Live lead notifications
   - Status updates

3. **Machine Learning**
   - Lead scoring ML model
   - Predictive filtering
   - Recommendation engine

4. **Integration**
   - CRM integration (Salesforce, HubSpot)
   - Email templates
   - SMS notifications

5. **Advanced Features**
   - Bulk operations
   - Scheduled exports
   - Custom fields
   - Lead tagging

## Troubleshooting

### TypeScript Compilation Errors
```bash
npm run build
# Check for type errors
# Run: npx tsc --noEmit
```

### API Integration Issues
```typescript
// Check types match API response
// Use Network tab to inspect actual response
// Update types/api.ts if needed
```

### Performance Issues
```typescript
// Use React DevTools Profiler
// Check for unnecessary re-renders
// Verify useSearch debouncing is working
```

## Summary

The TypeScript upgrade provides:
- ✅ 100% type safety
- ✅ Advanced search and filtering
- ✅ 20+ utility functions
- ✅ Better error handling
- ✅ Performance optimizations
- ✅ Comprehensive tooling
- ✅ Production-ready components
- ✅ Scalable architecture
- ✅ Developer experience
- ✅ Maintainability

All while maintaining compatibility with the existing Python backend!
