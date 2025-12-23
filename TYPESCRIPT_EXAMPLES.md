/**
 * TypeScript Integration Examples
 * Real-world usage patterns for NeoSafi Engine TypeScript components
 */

// ============================================================================
// EXAMPLE 1: Basic Search and Display
// ============================================================================

import React from 'react';
import { useLeads } from '@/hooks/useLeads';
import { useSearch } from '@/hooks/useSearch';

export function BasicSearchExample() {
  const { leads, loading, error } = useLeads();
  const { leads: filtered, searchQuery, setSearchQuery } = useSearch(leads);

  return (
    <div>
      <input
        type="text"
        value={searchQuery}
        onChange={(e) => setSearchQuery(e.target.value)}
        placeholder="Search leads..."
      />

      {loading && <p>Loading...</p>}
      {error && <p>Error: {error}</p>}

      <div>
        {filtered.map((lead) => (
          <div key={lead.name}>
            <h3>{lead.name}</h3>
            <p>Rating: {lead.rating}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

// ============================================================================
// EXAMPLE 2: Advanced Search with Filters
// ============================================================================

import { apiService } from '@/services/apiService';
import { SearchFilters } from '@/types/api';

export function AdvancedSearchExample() {
  const { leads, loading } = useLeads();
  const {
    leads: filtered,
    filters,
    setFilters,
    statistics,
    clearFilters,
  } = useSearch(leads);

  const handleApplyFilters = () => {
    const newFilters: SearchFilters = {
      minRating: 4.0,
      minReviews: 10,
      qualityScoreMin: 0.8,
      hasWebsite: true,
      realDataOnly: true,
    };
    setFilters(newFilters);
  };

  return (
    <div>
      <button onClick={handleApplyFilters}>Apply Premium Filters</button>
      <button onClick={clearFilters}>Clear All</button>

      <div>
        <p>Total: {statistics.total}</p>
        <p>Real Data: {statistics.realDataPercentage.toFixed(1)}%</p>
        <p>Avg Rating: {statistics.averageRating.toFixed(1)}</p>
      </div>

      <div>
        {filtered.map((lead) => (
          <LeadCard key={lead.name} lead={lead} />
        ))}
      </div>
    </div>
  );
}

// ============================================================================
// EXAMPLE 3: Data Export
// ============================================================================

import { generateCSV, generateJSON } from '@/utils/dataTransform';

export function ExportExample() {
  const { leads } = useLeads();

  const handleExportCSV = () => {
    const csv = generateCSV(leads);
    downloadFile(csv, 'leads.csv', 'text/csv');
  };

  const handleExportJSON = () => {
    const json = generateJSON(leads);
    downloadFile(json, 'leads.json', 'application/json');
  };

  const downloadFile = (content: string, filename: string, type: string) => {
    const element = document.createElement('a');
    element.setAttribute('href', `data:${type};charset=utf-8,${encodeURIComponent(content)}`);
    element.setAttribute('download', filename);
    element.click();
  };

  return (
    <div>
      <button onClick={handleExportCSV}>📊 Export CSV</button>
      <button onClick={handleExportJSON}>📄 Export JSON</button>
    </div>
  );
}

// ============================================================================
// EXAMPLE 4: Lead Generation Pipeline
// ============================================================================

import { Lead, RunRequest, RunResponse } from '@/types/api';

export async function leadGenerationPipeline(
  category: string,
  location: string
): Promise<Lead[]> {
  try {
    // 1. Fetch leads from API
    const request: RunRequest = {
      category,
      location,
      real_data_only: true,
      validation_enabled: true,
    };

    const result: RunResponse = await apiService.runEngine(request);

    if (!result.success) {
      throw new Error(result.error || 'Pipeline failed');
    }

    // 2. Process leads
    const leads = result.leads || [];
    console.log(`Fetched ${leads.length} leads`);

    // 3. Generate report
    const report = generateSummary(leads);
    console.log(`Real data: ${report.real_data_percentage.toFixed(1)}%`);
    console.log(`Avg quality: ${report.average_quality_score.toFixed(2)}`);

    return leads;
  } catch (error) {
    console.error('Pipeline error:', error);
    throw error;
  }
}

// ============================================================================
// EXAMPLE 5: Custom Hook Usage
// ============================================================================

export function CustomHookExample() {
  const { leads, loading, error, fetchLeads, clearLeads } = useLeads();
  const {
    leads: filtered,
    searchQuery,
    setSearchQuery,
    setSortField,
    statistics,
  } = useSearch(leads);

  React.useEffect(() => {
    fetchLeads(); // Fetch on mount
  }, []);

  const handleChangSort = (field: string) => {
    setSortField(field as any, true);
  };

  return (
    <div className="p-6">
      <h1>Lead Management</h1>

      {/* Search */}
      <input
        value={searchQuery}
        onChange={(e) => setSearchQuery(e.target.value)}
        placeholder="Search..."
        className="w-full p-2 border rounded"
      />

      {/* Sort */}
      <select onChange={(e) => handleChangSort(e.target.value)}>
        <option value="name">Sort by Name</option>
        <option value="rating">Sort by Rating</option>
        <option value="validation_score">Sort by Quality</option>
      </select>

      {/* Stats */}
      <div className="grid grid-cols-4 gap-4">
        <div>{statistics.total} Total</div>
        <div>{statistics.realDataPercentage.toFixed(0)}% Real</div>
        <div>{statistics.averageRating.toFixed(1)} ⭐</div>
        <div>{(statistics.averageQualityScore * 100).toFixed(0)}% Quality</div>
      </div>

      {/* Loading/Error */}
      {loading && <p>Loading...</p>}
      {error && <p className="text-red-600">{error}</p>}

      {/* Results */}
      {filtered.map((lead) => (
        <LeadCard key={lead.name} lead={lead} />
      ))}

      {/* Actions */}
      <button onClick={fetchLeads}>Refresh</button>
      <button onClick={clearLeads}>Clear</button>
    </div>
  );
}

// ============================================================================
// EXAMPLE 6: Data Transformation Pipeline
// ============================================================================

import * as transform from '@/utils/dataTransform';

export async function dataTransformationExample() {
  // 1. Fetch raw leads
  const response = await apiService.runEngine({
    category: 'Dentist',
    location: 'Paris',
  });
  let leads = response.leads || [];

  // 2. Filter for real data only
  leads = transform.filterRealDataOnly(leads);
  console.log(`Real data leads: ${leads.length}`);

  // 3. Filter by quality
  leads = transform.filterByQualityScore(leads, 0.8);
  console.log(`Quality leads: ${leads.length}`);

  // 4. Filter by rating
  leads = transform.filterByRating(leads, 4.0);
  console.log(`High rated leads: ${leads.length}`);

  // 5. Sort by priority
  leads = transform.sortLeads(leads, 'rating', false); // Descending

  // 6. Group by category
  const byCategory = transform.groupByCategory(leads);

  // 7. Calculate metrics
  const metrics = transform.calculateQualityMetrics(leads);
  console.log('Metrics:', metrics);

  // 8. Paginate
  const page1 = transform.paginateLeads(leads, 1, 20);
  console.log(`Page 1: ${page1.items.length}/${page1.total}`);

  // 9. Export
  const csv = transform.generateCSV(page1.items);
  const json = transform.generateJSON(page1.items);

  return { csv, json, metrics };
}

// ============================================================================
// EXAMPLE 7: Component with Full Integration
// ============================================================================

export function FullIntegrationComponent() {
  const [searchTerm, setSearchTerm] = React.useState('');
  const { leads, loading, error, fetchLeads } = useLeads();
  const { leads: filtered, filters, setFilters, statistics } = useSearch(leads);

  const handleSearch = (query: string) => {
    setSearchTerm(query);
  };

  const handleFilterQuality = () => {
    setFilters({
      qualityScoreMin: 0.9,
      realDataOnly: true,
    });
  };

  const handleExport = async () => {
    const csv = generateCSV(filtered);
    const link = document.createElement('a');
    link.href = `data:text/csv;charset=utf-8,${encodeURIComponent(csv)}`;
    link.download = `leads_${new Date().getTime()}.csv`;
    link.click();
  };

  React.useEffect(() => {
    fetchLeads();
  }, []);

  return (
    <div className="space-y-4 p-6">
      <h1 className="text-3xl font-bold">Lead Management</h1>

      {/* Search */}
      <input
        type="text"
        value={searchTerm}
        onChange={(e) => handleSearch(e.target.value)}
        placeholder="Search leads..."
        className="w-full p-2 border rounded-lg"
      />

      {/* Controls */}
      <div className="flex gap-2">
        <button
          onClick={handleFilterQuality}
          className="px-4 py-2 bg-blue-500 text-white rounded"
        >
          Filter Quality Only
        </button>
        <button
          onClick={handleExport}
          className="px-4 py-2 bg-green-500 text-white rounded"
        >
          Export CSV
        </button>
      </div>

      {/* Statistics */}
      <div className="grid grid-cols-4 gap-4 p-4 bg-gray-100 rounded">
        <div>
          <div className="font-bold text-lg">{statistics.total}</div>
          <div className="text-sm text-gray-600">Total Leads</div>
        </div>
        <div>
          <div className="font-bold text-lg">{statistics.realDataPercentage.toFixed(0)}%</div>
          <div className="text-sm text-gray-600">Real Data</div>
        </div>
        <div>
          <div className="font-bold text-lg">{statistics.averageRating.toFixed(1)}</div>
          <div className="text-sm text-gray-600">Avg Rating</div>
        </div>
        <div>
          <div className="font-bold text-lg">{(statistics.averageQualityScore * 100).toFixed(0)}%</div>
          <div className="text-sm text-gray-600">Avg Quality</div>
        </div>
      </div>

      {/* Status */}
      {loading && <p className="text-blue-600">Loading leads...</p>}
      {error && <p className="text-red-600">Error: {error}</p>}

      {/* Results */}
      <div className="space-y-2">
        {filtered.map((lead) => (
          <div key={lead.name} className="p-4 border rounded-lg">
            <h3 className="font-bold">{lead.name}</h3>
            <p className="text-sm text-gray-600">{lead.category} • {lead.location}</p>
            <p className="text-sm">
              Rating: {lead.rating || 'N/A'} ⭐ | Quality: {lead.validation_score ? `${(lead.validation_score * 100).toFixed(0)}%` : 'N/A'}
            </p>
            {lead.phone && <p className="text-blue-600">{lead.phone}</p>}
            {lead.website && <a href={lead.website} className="text-blue-600">{lead.website}</a>}
          </div>
        ))}
      </div>

      {filtered.length === 0 && !loading && (
        <p className="text-center text-gray-500">No leads found</p>
      )}
    </div>
  );
}

// ============================================================================
// EXAMPLE 8: Error Handling
// ============================================================================

export async function errorHandlingExample() {
  try {
    // Fetch leads
    const result = await apiService.runEngine({
      category: 'Dentist',
      location: 'Paris',
      real_data_only: true,
    });

    // Check response
    if (!result.success) {
      throw new Error(`API error: ${result.error}`);
    }

    if (!result.leads || result.leads.length === 0) {
      console.warn('No leads found');
      return [];
    }

    // Process
    const leads = result.leads;
    console.log(`Processed ${leads.length} leads`);

    return leads;
  } catch (error) {
    if (error instanceof Error) {
      console.error('Error:', error.message);
    } else {
      console.error('Unknown error:', error);
    }
    return [];
  }
}

// ============================================================================
// HELPER COMPONENT
// ============================================================================

interface LeadCardProps {
  lead: Lead;
}

function LeadCard({ lead }: LeadCardProps) {
  return (
    <div className="p-4 border rounded-lg hover:shadow-lg transition-shadow">
      <div className="flex justify-between items-start mb-2">
        <h3 className="font-bold text-lg">{lead.name}</h3>
        {lead.is_real_data && (
          <span className="px-2 py-1 bg-green-100 text-green-800 text-xs rounded">
            ✓ Real
          </span>
        )}
      </div>

      <p className="text-sm text-gray-600 mb-3">
        {lead.category} • {lead.location}
      </p>

      <div className="grid grid-cols-2 gap-2 text-sm mb-3">
        {lead.rating && <div>Rating: {lead.rating} ⭐</div>}
        {lead.reviews !== null && <div>Reviews: {lead.reviews}</div>}
        {lead.validation_score && (
          <div>Quality: {(lead.validation_score * 100).toFixed(0)}%</div>
        )}
        {lead.source && <div>Source: {lead.source}</div>}
      </div>

      <div className="flex gap-2 text-sm">
        {lead.phone && (
          <a href={`tel:${lead.phone}`} className="text-blue-600 hover:underline">
            📱 {lead.phone}
          </a>
        )}
        {lead.website && (
          <a
            href={lead.website}
            target="_blank"
            rel="noopener noreferrer"
            className="text-blue-600 hover:underline"
          >
            🌐 Website
          </a>
        )}
      </div>
    </div>
  );
}

// ============================================================================
// EXPORT ALL EXAMPLES
// ============================================================================

export default {
  BasicSearchExample,
  AdvancedSearchExample,
  ExportExample,
  leadGenerationPipeline,
  CustomHookExample,
  dataTransformationExample,
  FullIntegrationComponent,
  errorHandlingExample,
};
