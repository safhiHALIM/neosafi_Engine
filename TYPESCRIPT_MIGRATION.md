# TypeScript Migration Guide - NeoSafi Engine Frontend

## Overview
Complete TypeScript implementation of the NeoSafi Engine frontend for improved type safety, better IDE support, and maintainability.

## What Was Upgraded

### 1. **Type System** (`frontend/src/types/api.ts`)
- Complete API contract definitions
- Interfaces for all data structures:
  - `Lead` - Business lead information
  - `NeedsProfile` - Customer requirements
  - `Offer` - Business offerings
  - `ValidationReport` - Data quality metrics
  - `SearchFilters` - Advanced search options
  - Request/Response types for all API endpoints

**Benefits:**
- Compile-time error detection
- Autocomplete in IDE
- Self-documenting code
- Prevents runtime type errors

### 2. **API Service Layer** (`frontend/src/services/apiService.ts`)
Comprehensive type-safe service for all backend communication:

```typescript
// All methods are fully typed
const results = await apiService.runEngine({
  category: "Dentist",
  location: "Paris",
  real_data_only: true,
  validation_enabled: true
});

// Search with advanced filtering
const filtered = apiService.searchLeads(leads, "Paris", {
  minRating: 4.0,
  hasWebsite: true
});

// Export in multiple formats
const csv = apiService.exportToCSV(leads);
const json = apiService.exportToJSON(leads);
```

**Key Methods:**
- `runEngine()` - Execute lead generation pipeline
- `validateData()` - Validation-only operation
- `searchLeads()` - Advanced search with filters
- `sortLeads()` - Sort by any lead field
- `groupLeads()` - Group leads by category
- `exportToCSV()` / `exportToJSON()` - Export functionality
- `getStatistics()` - Compute lead statistics

**Benefits:**
- Reusable across components
- Consistent error handling
- Caching support
- Type-safe parameters and returns

### 3. **Search Hook** (`frontend/src/hooks/useSearch.ts`)
React hook for search, filter, and sort functionality:

```typescript
const {
  leads,           // Filtered leads
  searchQuery,     // Current search text
  setSearchQuery,  // Update search
  filters,         // Current filters
  setFilters,      // Update filters
  setSortField,    // Change sort field
  clearFilters,    // Reset all filters
  isFiltered,      // Boolean: are filters active?
  statistics       // Statistics object
} = useSearch(leads);
```

**Features:**
- Debounced search (300ms) for performance
- Multi-field search (name, category, address, etc.)
- Real-time filtering:
  - Minimum rating
  - Minimum reviews
  - Quality score range
  - Has website/phone
  - Real data only
- Multiple sort options
- Live statistics calculation
- No API calls (client-side filtering)

**Benefits:**
- Responsive UI
- Instant feedback
- Reduced server load
- Reusable in any component

### 4. **Leads Hook** (`frontend/src/hooks/useLeads.ts`)
React hook for lead data management:

```typescript
const {
  leads,          // Array of leads
  loading,        // Loading state
  error,          // Error message
  fetchLeads,     // Fetch from API
  validateLeads,  // Validate only
  clearLeads,     // Reset state
  isLoading,      // Shorthand for loading
  hasError        // Shorthand for error
} = useLeads();
```

**Features:**
- Automatic API calls with error handling
- Loading and error states
- Request deduplication (avoid duplicate calls)
- Automatic cleanup on unmount
- Retry mechanism
- Optional caching

**Benefits:**
- Simplified component logic
- Consistent error handling
- Memory leak prevention
- Reusable across all components

### 5. **Advanced Search Component** (`frontend/src/components/AdvancedSearch.tsx`)
Full-featured TypeScript React component:

```typescript
<AdvancedSearch
  leads={leads}
  onLeadsChange={(filtered) => setLeads(filtered)}
/>
```

**Features:**
- Real-time search bar
- Advanced filtering panel
- Statistics dashboard
- Multiple sort options
- CSV/JSON export
- Filter state management
- Results counter

**UI Elements:**
- Search input with icon
- Filter button (shows if active)
- Statistics button
- Sort dropdown
- Export buttons (CSV/JSON)
- Clear filters button
- Filter panel with sliders and checkboxes
- Statistics panel with metrics
- Results summary

### 6. **Main App Component** (`frontend/src/App.tsx`)
Completely rewritten in TypeScript with:

```typescript
interface AppState {
  category: string;
  location: string;
  realDataOnly: boolean;
  validationEnabled: boolean;
  loading: boolean;
  error: string | null;
  filteredLeads: Lead[];
}
```

**Features:**
- Typed state management
- Integration of all hooks and services
- Advanced search integration
- Error handling with user-friendly messages
- Real data percentage display
- Results summary
- Lead card display
- Responsive design
- Loading states
- Keyboard shortcuts (Enter to search)

**Layout:**
- Header with app title and stats
- Search panel (category, location, checkboxes)
- Advanced search panel (conditionally shown)
- Results summary cards
- Leads list with details
- Empty state
- Footer

## File Structure
```
frontend/src/
├── types/
│   └── api.ts                 # Type definitions (NEW)
├── services/
│   └── apiService.ts          # API service layer (NEW)
├── hooks/
│   ├── useSearch.ts           # Search hook (NEW)
│   └── useLeads.ts            # Leads hook (NEW)
├── components/
│   └── AdvancedSearch.tsx      # Search component (NEW)
├── App.tsx                     # Main component (MIGRATED)
├── main.tsx                    # Entry point (UPDATED)
└── index.css                   # Styles (UNCHANGED)
```

## Migration Steps

### Step 1: Update HTML Entry Point
Update `index.html` to reference `main.tsx` instead of `main.jsx`:
```html
<script type="module" src="/src/main.tsx"></script>
```

### Step 2: Configure TypeScript
Ensure `vite.config.js` uses the React plugin:
```javascript
import react from '@vitejs/plugin-react'
export default {
  plugins: [react()],
  // ... other config
}
```

### Step 3: Create TypeScript Config (Optional)
Create `tsconfig.json` if not present:
```json
{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "esModuleInterop": true,
    "jsx": "react-jsx",
    "strict": true,
    "resolveJsonModule": true,
    "moduleResolution": "bundler"
  }
}
```

### Step 4: Install Type Packages
Already installed (if not, run):
```bash
npm install --save-dev @types/react @types/react-dom typescript
```

### Step 5: Test the Build
```bash
npm run build
```

## Key Improvements

### Type Safety
- ✅ Compile-time error detection
- ✅ IDE autocomplete and suggestions
- ✅ Self-documenting code
- ✅ Refactor safely with confidence

### Developer Experience
- ✅ Better IDE support
- ✅ Faster development with autocomplete
- ✅ Inline documentation in type definitions
- ✅ Easier to understand code structure

### Maintainability
- ✅ Clear contracts between components
- ✅ Easier to find bugs
- ✅ Refactoring is safer
- ✅ New team members learn faster

### Performance
- ✅ Client-side filtering (no server calls)
- ✅ Debounced search
- ✅ Request deduplication
- ✅ Proper cleanup prevents memory leaks

### User Experience
- ✅ Real-time search and filtering
- ✅ Advanced filtering options
- ✅ Export to CSV/JSON
- ✅ Statistics dashboard
- ✅ Data quality indicators
- ✅ Loading states and error handling

## Breaking Changes

### If Using Old JSX Components
Remove old JSX files:
- `App.jsx` - Replaced by `App.tsx`
- `main.jsx` - Replaced by `main.tsx`

These are now replaced with type-safe TypeScript versions.

## API Integration

The TypeScript layer is compatible with the existing Python backend:

### Backend API Endpoints Used:
1. **POST `/api/run`** - Execute lead generation
   - Input: `RunRequest`
   - Output: `RunResponse`

2. **POST `/api/validate`** - Validate data
   - Input: `ValidateRequest`
   - Output: `ValidationReport`

### Response Structure:
```typescript
{
  "leads": [
    {
      "name": "Business Name",
      "address": "Street Address",
      "phone": "Phone Number",
      "website": "URL",
      "rating": 4.5,
      "reviews": 42,
      "category": "Category",
      "location": "City",
      "source": "OpenStreetMap",
      "is_real_data": true,
      "validation_score": 0.95
    }
  ],
  "metadata": {
    "total": 10,
    "real_data_count": 9,
    "average_score": 0.92
  }
}
```

## Testing

### Unit Tests Example:
```typescript
import { renderHook, act } from '@testing-library/react';
import { useSearch } from './useSearch';

test('search filters leads correctly', () => {
  const leads: Lead[] = [
    { name: 'Paris Dental', location: 'Paris' },
    { name: 'Berlin Dental', location: 'Berlin' }
  ];

  const { result } = renderHook(() => useSearch(leads));

  act(() => {
    result.current.setSearchQuery('Paris');
  });

  expect(result.current.leads).toHaveLength(1);
  expect(result.current.leads[0].name).toBe('Paris Dental');
});
```

## Browser Compatibility

- ✅ Chrome/Edge: 100+
- ✅ Firefox: 100+
- ✅ Safari: 15+
- ✅ Mobile browsers: Modern versions

## Deployment

No changes needed to deployment:
1. Run `npm run build`
2. Deploy `dist/` folder as usual
3. TypeScript compiles to JavaScript during build

## Common Issues & Solutions

### Issue: "Cannot find module '@/types/api'"
**Solution:** Check import paths are correct (use relative paths)

### Issue: "Property does not exist on type Lead"
**Solution:** Check type definitions in `types/api.ts`

### Issue: "Build fails with TypeScript errors"
**Solution:** Run `npm run build` to see full errors, check `tsconfig.json`

### Issue: "API returns different structure than expected"
**Solution:** Update type definitions in `types/api.ts` to match backend

## Next Steps

1. **Delete old JSX files:**
   ```bash
   rm src/App.jsx src/main.jsx
   ```

2. **Verify build:**
   ```bash
   npm run build
   ```

3. **Test locally:**
   ```bash
   npm run dev
   ```

4. **Deploy:**
   Follow your standard deployment process

## Support & Documentation

- **TypeScript Handbook:** https://www.typescriptlang.org/docs/
- **React TypeScript Guide:** https://react.dev/learn/typescript
- **Vite Docs:** https://vitejs.dev/
- **Lucide Icons:** https://lucide.dev/

## Summary

The TypeScript migration provides:
- ✅ 100% type safety
- ✅ Advanced search capabilities
- ✅ Better error handling
- ✅ Improved developer experience
- ✅ Maintainable codebase
- ✅ Production-ready components
- ✅ No breaking changes to API
- ✅ Backward compatible with Python backend

All functionality is preserved while adding type safety and advanced features!
