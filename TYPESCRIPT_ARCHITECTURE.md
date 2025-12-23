# TypeScript Architecture & System Design

## System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         NeoSafi Engine (TypeScript)                      │
└─────────────────────────────────────────────────────────────────────────┘

┌─ FRONTEND LAYER (React + TypeScript) ────────────────────────────────────┐
│                                                                            │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │                    App.tsx (Main Component)                      │   │
│  │  ┌────────────┐  ┌──────────┐  ┌──────────┐  ┌────────────────┐ │   │
│  │  │  Search   │  │ Checkbox │  │ Advanced │  │  Results       │ │   │
│  │  │  Panel    │  │  Toggle  │  │  Search  │  │  Summary       │ │   │
│  │  └────────────┘  └──────────┘  └──────────┘  └────────────────┘ │   │
│  └──────────────────────────────────────────────────────────────────┘   │
│                                  ↓                                        │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │               Custom React Hooks (TypeScript)                    │   │
│  │                                                                  │   │
│  │  ┌──────────────────────┐  ┌──────────────────────┐           │   │
│  │  │   useLeads Hook      │  │  useSearch Hook      │           │   │
│  │  ├──────────────────────┤  ├──────────────────────┤           │   │
│  │  │ • fetchLeads()       │  │ • setSearchQuery()   │           │   │
│  │  │ • validateLeads()    │  │ • setFilters()       │           │   │
│  │  │ • clearLeads()       │  │ • setSortField()     │           │   │
│  │  │ • Loading state      │  │ • clearFilters()     │           │   │
│  │  │ • Error state        │  │ • Calculate stats    │           │   │
│  │  │ • Dedup requests     │  │ • Debounced search   │           │   │
│  │  └──────────────────────┘  └──────────────────────┘           │   │
│  └──────────────────────────────────────────────────────────────────┘   │
│                                  ↓                                        │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │            API Service Layer (apiService.ts)                    │   │
│  │                                                                  │   │
│  │  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────┐ │   │
│  │  │ runEngine()      │  │ searchLeads()    │  │ exportToCSV()│ │   │
│  │  │ validateData()   │  │ sortLeads()      │  │exportToJSON()│ │   │
│  │  │ groupLeads()     │  │getStatistics()   │  │              │ │   │
│  │  └──────────────────┘  └──────────────────┘  └──────────────┘ │   │
│  └──────────────────────────────────────────────────────────────────┘   │
│                                  ↓                                        │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │         Data Transformation Layer (dataTransform.ts)            │   │
│  │                                                                  │   │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────┐   │   │
│  │  │Formatting│  │ Grouping │  │Filtering │  │   Sorting    │   │   │
│  │  ├──────────┤  ├──────────┤  ├──────────┤  ├──────────────┤   │   │
│  │  │formatLead│  │groupBy   │  │filterBy  │  │ sortLeads    │   │   │
│  │  │extractDom│  │Category()│  │Quality() │  │ dedupliciate │   │   │
│  │  └──────────┘  └──────────┘  └──────────┘  └──────────────┘   │   │
│  │                                                                  │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐ │   │
│  │  │Export Utils  │  │ Stats Utils  │  │  Pagination Utils    │ │   │
│  │  ├──────────────┤  ├──────────────┤  ├──────────────────────┤ │   │
│  │  │generateCSV() │  │calculateQual │  │paginateLeads()       │ │   │
│  │  │generateJSON()│  │mergeLeads()  │  │generateSummary()     │ │   │
│  │  └──────────────┘  └──────────────┘  └──────────────────────┘ │   │
│  └──────────────────────────────────────────────────────────────────┘   │
│                                  ↓                                        │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │              Type System (types/api.ts)                          │   │
│  │                                                                  │   │
│  │  Lead │ NeedsProfile │ Offer │ ValidationReport │ SearchFilters│   │
│  │  RunRequest │ RunResponse │ ValidateRequest │ ResponseMetadata │   │
│  └──────────────────────────────────────────────────────────────────┘   │
└────────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─ API COMMUNICATION LAYER ──────────────────────────────────────────────────┐
│                                                                             │
│  HTTP/REST with axios                                                      │
│  Request: POST /api/run, POST /api/validate                               │
│  Response: JSON with typed Lead[], ValidationReport                       │
└────────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─ BACKEND LAYER (Python/FastAPI) ──────────────────────────────────────────┐
│                                                                             │
│  /api/run ────→ scraper.py ────→ Multiple data sources:                   │
│                 ├─ OpenStreetMap (Nominatim)                              │
│                 ├─ Google Maps                                             │
│                 ├─ Yelp API                                                │
│                 └─ Mock data (fallback)                                    │
│                                                                             │
│  /api/validate ─→ validator.py → validation_report                        │
│                  ├─ Field validation                                       │
│                  ├─ Mock detection                                         │
│                  ├─ Consistency checks                                     │
│                  └─ Quality scoring                                        │
└────────────────────────────────────────────────────────────────────────────┘
```

## Data Flow Diagram

```
USER
  │
  ├─→ Enter: Category (e.g., "Dentist")
  ├─→ Enter: Location (e.g., "Paris")
  ├─→ Toggle: "Real Data Only"
  ├─→ Toggle: "Validate Data Quality"
  │
  ↓
App.tsx receives inputs
  │
  ├─→ State: { category, location, realDataOnly, validationEnabled }
  │
  ↓
handleSearch() executes:
  │
  ├─→ apiService.runEngine(RunRequest)
  │   ├─ Validates inputs
  │   └─ Sends to backend API
  │
  ↓
Backend processes (Python):
  │
  ├─→ scraper.py
  │   ├─ Query OpenStreetMap
  │   ├─ Query Google Maps
  │   ├─ Query Yelp API
  │   └─ Combine results
  │
  ├─→ validator.py (if enabled)
  │   ├─ Validate each field
  │   ├─ Detect mock data
  │   ├─ Calculate quality score
  │   └─ Add is_real_data flag
  │
  ↓
Response: RunResponse with:
  │
  ├─ leads: Lead[]
  ├─ metadata: ResponseMetadata
  └─ success: boolean
  │
  ↓
Frontend receives typed response
  │
  ├─→ setState({ filteredLeads: response.leads })
  │
  ↓
useSearch Hook processes:
  │
  ├─→ Stores in hooks state
  ├─→ Ready for search/filter
  ├─→ Calculates statistics
  │
  ↓
AdvancedSearch Component displays:
  │
  ├─ Search bar
  ├─ Filter controls
  ├─ Statistics dashboard
  ├─ Sort options
  └─ Export buttons
  │
  ↓
User can:
  │
  ├─ Search (debounced)
  ├─ Filter (client-side)
  ├─ Sort (client-side)
  ├─ View statistics
  └─ Export (CSV/JSON)
```

## Type Safety Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                   TypeScript Type Safety                         │
└─────────────────────────────────────────────────────────────────┘

Request Type Safety:
┌──────────────────────────────────────┐
│  RunRequest (TypeScript Interface)   │
├──────────────────────────────────────┤
│  category: string (REQUIRED)         │
│  location: string (REQUIRED)         │
│  real_data_only?: boolean (OPTIONAL) │
│  validation_enabled?: boolean        │
└──────────────────────────────────────┘
            ↓
    Compile-time validation:
    ❌ Missing category? ERROR
    ❌ Wrong type? ERROR
    ✅ All required fields present ✓
            ↓
    Sends to API

Response Type Safety:
┌──────────────────────────────────────┐
│  RunResponse (TypeScript Interface)  │
├──────────────────────────────────────┤
│  leads: Lead[] (REQUIRED)            │
│  metadata?: ResponseMetadata         │
│  success: boolean (REQUIRED)         │
│  error?: string (OPTIONAL)           │
└──────────────────────────────────────┘
            ↓
    Receives from API
            ↓
    Compile-time validation:
    ✅ Access response.leads ✓ (is Lead[])
    ✅ Access response.success ✓ (is boolean)
    ❌ Access response.invalidField ✗ ERROR
            ↓
    Safe to process

Lead Type Safety:
┌──────────────────────────────────────┐
│  Lead (TypeScript Interface)         │
├──────────────────────────────────────┤
│  name: string                        │
│  category?: string                   │
│  location?: string                   │
│  rating?: number (0-5)               │
│  reviews?: number | null             │
│  is_real_data?: boolean              │
│  validation_score?: number (0-1)     │
│  ... (10 more fields)                │
└──────────────────────────────────────┘
            ↓
    Guaranteed field availability:
    ✅ lead.name - always string
    ✅ lead.rating - safe to access if present
    ❌ lead.unknownField - compile error
            ↓
    Can safely map and render
```

## Component Composition

```
App.tsx
│
├─→ useLeads Hook
│   ├─ State: { leads, loading, error }
│   └─ Methods: { fetchLeads, validateLeads, clearLeads }
│
├─→ useSearch Hook  
│   ├─ Input: leads from useLeads
│   ├─ State: { searchQuery, filters, sortField }
│   ├─ Output: { filtered leads, statistics }
│   └─ Methods: { setSearchQuery, setFilters, setSortField }
│
├─→ Search Panel
│   ├─ Category input
│   ├─ Location input
│   ├─ Real data toggle
│   └─ Validation toggle
│
├─→ AdvancedSearch Component
│   ├─ Receives: { leads, onLeadsChange }
│   ├─ Uses internally:
│   │   ├─ useSearch Hook
│   │   └─ apiService methods
│   ├─ Features:
│   │   ├─ Search bar
│   │   ├─ Filter panel
│   │   ├─ Sort controls
│   │   ├─ Export buttons
│   │   └─ Statistics display
│   └─ Emits: filtered leads onChange
│
└─→ Results Section
    ├─ Statistics cards
    ├─ Leads list
    └─ Lead cards with details
```

## Performance Optimization

```
┌──────────────────────────────────────────────┐
│         Performance Optimization             │
└──────────────────────────────────────────────┘

Search Performance:
┌─────────────────────┐
│ User types "Paris"  │
├─────────────────────┤
│ Debounce (300ms)    │ ← Wait to avoid re-renders
│ Filter leads        │ ← Client-side (instant)
│ Update UI           │ ← Once after debounce
└─────────────────────┘
Result: <100ms response time

Filter Performance:
┌─────────────────────┐
│ Apply filters:      │
│ - min rating: 4.0   │
│ - has website       │
│ - quality > 0.8     │
├─────────────────────┤
│ No API calls        │ ← All client-side
│ Instant filtering   │
│ Live statistics     │
└─────────────────────┘
Result: <50ms response time

Sort Performance:
┌─────────────────────┐
│ Sort by:            │
│ - Rating (desc)     │
│ - Name (asc)        │
│ - Quality (desc)    │
├─────────────────────┤
│ Client-side sort    │ ← No server round-trip
│ <100ms execution    │
└─────────────────────┘
Result: <100ms response time

Export Performance:
┌─────────────────────┐
│ Generate CSV/JSON   │
│ with 1000 leads     │
├─────────────────────┤
│ Transform data      │ ← <50ms
│ Generate format     │ ← <100ms
│ Create blob         │ ← <50ms
│ Trigger download    │ ← instant
└─────────────────────┘
Result: <200ms total time
```

## State Management

```
App Component State:
{
  category: string,
  location: string,
  realDataOnly: boolean,
  validationEnabled: boolean,
  loading: boolean,
  error: string | null,
  filteredLeads: Lead[]
}

useLeads Hook State:
{
  leads: Lead[],
  loading: boolean,
  error: string | null,
  cache: Map<string, Lead[]>
}

useSearch Hook State:
{
  leads: Lead[] (filtered),
  searchQuery: string,
  filters: SearchFilters,
  sortField: keyof Lead,
  sortAscending: boolean,
  statistics: Statistics
}

SearchFilters State:
{
  minRating?: number,
  minReviews?: number,
  qualityScoreMin?: number,
  hasWebsite?: boolean,
  hasPhone?: boolean,
  realDataOnly?: boolean
}

Statistics State:
{
  total: number,
  realDataPercentage: number,
  averageRating: number,
  averageQualityScore: number,
  sourceDistribution: Record<string, number>,
  categoryDistribution: Record<string, number>
}
```

## Error Handling Flow

```
┌────────────────────────────────────────────┐
│           Error Handling Strategy          │
└────────────────────────────────────────────┘

API Error:
  │
  ├─ Fetch request fails
  │   ├─ Network error
  │   ├─ Server error (5xx)
  │   └─ Timeout
  │
  ├─ Caught by try-catch in apiService
  │
  ├─ useLeads hook receives error
  │   ├─ Sets error state
  │   ├─ Logs to console
  │   └─ Returns empty array
  │
  ├─ App component receives error
  │   ├─ Displays error message to user
  │   └─ Disables search button
  │
  └─ User sees friendly error message

Validation Error:
  │
  ├─ Input validation fails
  │   ├─ Category is empty
  │   ├─ Location is empty
  │   └─ Invalid combination
  │
  ├─ Error set in App state
  │
  ├─ Warning displayed to user
  │   └─ "Please enter both category and location"
  │
  └─ Search button remains disabled

Data Error:
  │
  ├─ Response has no leads
  │   └─ Set error state
  │
  ├─ Display "No leads found"
  │
  └─ Suggest different criteria

Filter Error:
  │
  ├─ Invalid filter values
  │   ├─ Caught by TypeScript
  │   └─ Compile-time prevention
  │
  └─ Runtime: Default values applied
```

## Summary

This TypeScript architecture provides:
- ✅ Type safety across all layers
- ✅ Clear separation of concerns
- ✅ Reusable hooks and services
- ✅ Performant client-side operations
- ✅ Robust error handling
- ✅ Scalable data flow
- ✅ Maintainable codebase
- ✅ Production-ready components

All while maintaining compatibility with the Python backend!
