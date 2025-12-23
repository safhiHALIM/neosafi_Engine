/**
 * AdvancedSearch Component - Enhanced TypeScript search interface
 * Provides filtering, sorting, grouping, and export functionality
 */

import React, { useState } from 'react';
import {
  Search,
  Filter,
  Download,
  RotateCcw,
  ChevronDown,
  BarChart3,
} from 'lucide-react';
import { Lead, SearchFilters } from '../types/api';
import { useSearch } from '../hooks/useSearch';
import { apiService } from '../services/apiService';

interface AdvancedSearchProps {
  leads: Lead[];
  onLeadsChange?: (leads: Lead[]) => void;
}

export const AdvancedSearch: React.FC<AdvancedSearchProps> = ({
  leads,
  onLeadsChange,
}) => {
  const [showFilters, setShowFilters] = useState(false);
  const [showStats, setShowStats] = useState(false);
  const [sortBy, setSortBy] = useState<string>('priority_score');

  const {
    leads: filteredLeads,
    searchQuery,
    setSearchQuery,
    filters,
    setFilters,
    setSortField,
    clearFilters,
    isFiltered,
    statistics,
  } = useSearch(leads);

  // Apply sorting when sort field changes
  React.useEffect(() => {
    const field = sortBy as keyof Lead;
    setSortField(field, true);
  }, [sortBy, setSortField]);

  // Notify parent of changes
  React.useEffect(() => {
    onLeadsChange?.(filteredLeads);
  }, [filteredLeads, onLeadsChange]);

  // Handle filter changes
  const handleFilterChange = (newFilters: Partial<SearchFilters>) => {
    setFilters({ ...filters, ...newFilters });
  };

  // Handle export
  const handleExport = (format: 'csv' | 'json') => {
    const data = format === 'csv'
      ? apiService.exportToCSV(filteredLeads)
      : apiService.exportToJSON(filteredLeads);

    const filename = `leads_${Date.now()}.${format}`;
    const element = document.createElement('a');
    element.setAttribute(
      'href',
      `data:text/${format === 'csv' ? 'csv' : 'json'};charset=utf-8,${encodeURIComponent(
        data
      )}`
    );
    element.setAttribute('download', filename);
    element.style.display = 'none';
    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);
  };

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-6 space-y-4">
      {/* Search Bar */}
      <div className="relative">
        <Search className="absolute left-3 top-3 w-5 h-5 text-gray-400" />
        <input
          type="text"
          placeholder="Search by name, address, category, or source..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none transition-colors"
        />
      </div>

      {/* Controls */}
      <div className="flex flex-wrap gap-2">
        <button
          onClick={() => setShowFilters(!showFilters)}
          className="flex items-center gap-2 px-4 py-2 bg-blue-50 text-blue-700 rounded-lg hover:bg-blue-100 transition-colors"
        >
          <Filter className="w-4 h-4" />
          Filters {isFiltered && <span className="bg-blue-600 text-white px-2 py-0.5 rounded text-xs">Active</span>}
        </button>

        <button
          onClick={() => setShowStats(!showStats)}
          className="flex items-center gap-2 px-4 py-2 bg-green-50 text-green-700 rounded-lg hover:bg-green-100 transition-colors"
        >
          <BarChart3 className="w-4 h-4" />
          Statistics
        </button>

        <select
          value={sortBy}
          onChange={(e) => setSortBy(e.target.value)}
          className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none transition-colors"
        >
          <option value="priority_score">Sort by: Priority Score</option>
          <option value="name">Sort by: Name</option>
          <option value="rating">Sort by: Rating</option>
          <option value="reviews">Sort by: Reviews</option>
          <option value="validation_score">Sort by: Quality</option>
        </select>

        <div className="flex gap-1 ml-auto">
          <button
            onClick={() => handleExport('csv')}
            className="flex items-center gap-2 px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors"
            title="Export as CSV"
          >
            <Download className="w-4 h-4" />
            CSV
          </button>
          <button
            onClick={() => handleExport('json')}
            className="flex items-center gap-2 px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors"
            title="Export as JSON"
          >
            <Download className="w-4 h-4" />
            JSON
          </button>
        </div>

        {isFiltered && (
          <button
            onClick={clearFilters}
            className="flex items-center gap-2 px-4 py-2 bg-red-50 text-red-700 rounded-lg hover:bg-red-100 transition-colors"
          >
            <RotateCcw className="w-4 h-4" />
            Clear Filters
          </button>
        )}
      </div>

      {/* Filters Panel */}
      {showFilters && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 p-4 bg-gray-50 rounded-lg border border-gray-200">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Minimum Rating
            </label>
            <input
              type="number"
              min="0"
              max="5"
              step="0.1"
              value={filters.minRating ?? ''}
              onChange={(e) =>
                handleFilterChange({
                  minRating: e.target.value ? parseFloat(e.target.value) : undefined,
                })
              }
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none"
              placeholder="e.g. 3.5"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Minimum Reviews
            </label>
            <input
              type="number"
              min="0"
              value={filters.minReviews ?? ''}
              onChange={(e) =>
                handleFilterChange({
                  minReviews: e.target.value ? parseInt(e.target.value) : undefined,
                })
              }
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none"
              placeholder="e.g. 10"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Minimum Quality Score
            </label>
            <input
              type="number"
              min="0"
              max="1"
              step="0.1"
              value={filters.qualityScoreMin ?? ''}
              onChange={(e) =>
                handleFilterChange({
                  qualityScoreMin: e.target.value ? parseFloat(e.target.value) : undefined,
                })
              }
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none"
              placeholder="e.g. 0.7"
            />
          </div>

          <div className="flex items-center gap-2">
            <input
              type="checkbox"
              id="hasWebsite"
              checked={filters.hasWebsite ?? false}
              onChange={(e) =>
                handleFilterChange({ hasWebsite: e.target.checked || undefined })
              }
              className="w-4 h-4 rounded border-gray-300 text-blue-600 cursor-pointer"
            />
            <label htmlFor="hasWebsite" className="text-sm font-medium text-gray-700 cursor-pointer">
              Must have website
            </label>
          </div>

          <div className="flex items-center gap-2">
            <input
              type="checkbox"
              id="hasPhone"
              checked={filters.hasPhone ?? false}
              onChange={(e) =>
                handleFilterChange({ hasPhone: e.target.checked || undefined })
              }
              className="w-4 h-4 rounded border-gray-300 text-blue-600 cursor-pointer"
            />
            <label htmlFor="hasPhone" className="text-sm font-medium text-gray-700 cursor-pointer">
              Must have phone
            </label>
          </div>
        </div>
      )}

      {/* Statistics Panel */}
      {showStats && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 p-4 bg-blue-50 rounded-lg border border-blue-200">
          <div className="text-center">
            <div className="text-2xl font-bold text-blue-600">{statistics.total}</div>
            <div className="text-xs text-gray-600">Total Leads</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-green-600">
              {statistics.realDataPercentage.toFixed(0)}%
            </div>
            <div className="text-xs text-gray-600">Real Data</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-yellow-600">
              {statistics.averageRating.toFixed(1)}
            </div>
            <div className="text-xs text-gray-600">Avg Rating</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-purple-600">
              {(statistics.averageQualityScore * 100).toFixed(0)}%
            </div>
            <div className="text-xs text-gray-600">Avg Quality</div>
          </div>
        </div>
      )}

      {/* Results Summary */}
      <div className="text-sm text-gray-600">
        Showing {filteredLeads.length} of {leads.length} leads
        {isFiltered && ` (filtered from ${statistics.total})`}
      </div>
    </div>
  );
};

export default AdvancedSearch;
