import { useState } from 'react'
import axios from 'axios'
import { Search, MapPin, List, Play, Loader2, Mail, Phone, Star, Globe, AlertCircle } from 'lucide-react'

function App() {
  const [category, setCategory] = useState('Dentist')
  const [city, setCity] = useState('Paris')
  const [limit, setLimit] = useState(5)
  const [loading, setLoading] = useState(false)
  const [leads, setLeads] = useState([])
  const [error, setError] = useState(null)
  const [realDataOnly, setRealDataOnly] = useState(true)
  const [validationEnabled, setValidationEnabled] = useState(true)

  const handleRun = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError(null)
    setLeads([])

    try {
      const response = await axios.post('http://localhost:8000/api/run', {
        category,
        city,
        limit: parseInt(limit),
        headless: true,
        real_data_only: realDataOnly,
        validation_enabled: validationEnabled
      })
      setLeads(response.data)
    } catch (err) {
      console.error(err)
      setError('Failed to fetch leads. Make sure the backend is running.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50 text-gray-900 font-sans">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="bg-blue-600 p-2 rounded-lg">
              <Search className="w-5 h-5 text-white" />
            </div>
            <h1 className="text-xl font-bold text-gray-900">NeoSafi Engine</h1>
          </div>
          <div className="text-sm text-gray-500">
            Local Business Lead Generator
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
          
          {/* Sidebar / Configuration */}
          <div className="lg:col-span-1 space-y-6">
            <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-200">
              <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
                <List className="w-5 h-5 text-blue-600" />
                Configuration
              </h2>
              
              <form onSubmit={handleRun} className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Business Category
                  </label>
                  <div className="relative">
                    <Search className="absolute left-3 top-2.5 w-4 h-4 text-gray-400" />
                    <input
                      type="text"
                      value={category}
                      onChange={(e) => setCategory(e.target.value)}
                      className="w-full pl-9 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none transition-colors"
                      placeholder="e.g. Dentist"
                      required
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    City / Location
                  </label>
                  <div className="relative">
                    <MapPin className="absolute left-3 top-2.5 w-4 h-4 text-gray-400" />
                    <input
                      type="text"
                      value={city}
                      onChange={(e) => setCity(e.target.value)}
                      className="w-full pl-9 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none transition-colors"
                      placeholder="e.g. Paris"
                      required
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Limit Results: {limit}
                  </label>
                  <input
                    type="range"
                    min="1"
                    max="20"
                    value={limit}
                    onChange={(e) => setLimit(e.target.value)}
                    className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer accent-blue-600"
                  />
                </div>

                <div className="space-y-3 pt-4 border-t border-gray-200">
                  <label className="flex items-center gap-3 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={validationEnabled}
                      onChange={(e) => setValidationEnabled(e.target.checked)}
                      className="w-4 h-4 rounded border-gray-300 text-blue-600 cursor-pointer"
                    />
                    <span className="text-sm font-medium text-gray-700">
                      Validate Data Quality
                    </span>
                  </label>
                  <label className="flex items-center gap-3 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={realDataOnly}
                      onChange={(e) => setRealDataOnly(e.target.checked)}
                      className="w-4 h-4 rounded border-gray-300 text-blue-600 cursor-pointer"
                    />
                    <span className="text-sm font-medium text-gray-700">
                      Real Data Only
                    </span>
                  </label>
                  <p className="text-xs text-gray-500 mt-2">
                    {validationEnabled && realDataOnly 
                      ? '✓ Only verified real data will be shown'
                      : validationEnabled
                      ? '⚠ Real and test data will be shown'
                      : '✗ No validation - all data shown'
                    }
                  </p>
                </div>

                <button
                  type="submit"
                  disabled={loading}
                  className="w-full flex items-center justify-center gap-2 bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2.5 px-4 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {loading ? (
                    <>
                      <Loader2 className="w-4 h-4 animate-spin" />
                      Processing...
                    </>
                  ) : (
                    <>
                      <Play className="w-4 h-4" />
                      Launch Prospecting
                    </>
                  )}
                </button>
              </form>
            </div>

            {/* Stats (Placeholder) */}
            {leads.length > 0 && (
              <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-200">
                <h3 className="text-sm font-medium text-gray-500 mb-4">Session Stats</h3>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <div className="text-2xl font-bold text-gray-900">{leads.length}</div>
                    <div className="text-xs text-gray-500">Leads Found</div>
                  </div>
                  <div>
                    <div className="text-2xl font-bold text-green-600">
                      {(leads.reduce((acc, l) => acc + (l.priority_score || 0), 0) / leads.length).toFixed(1)}
                    </div>
                    <div className="text-xs text-gray-500">Avg Score</div>
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* Main Results Area */}
          <div className="lg:col-span-3 space-y-6">
            {error && (
              <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg flex items-center gap-2">
                <AlertCircle className="w-5 h-5" />
                {error}
              </div>
            )}

            {!loading && leads.length === 0 && !error && (
              <div className="bg-white rounded-xl border border-gray-200 p-12 text-center">
                <div className="bg-blue-50 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                  <Search className="w-8 h-8 text-blue-600" />
                </div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">Ready to Prospect</h3>
                <p className="text-gray-500 max-w-md mx-auto">
                  Configure your search parameters on the left and click "Launch Prospecting" to find local business leads.
                </p>
              </div>
            )}

            {leads.map((lead, index) => (
              <div key={index} className="bg-white rounded-xl border border-gray-200 overflow-hidden shadow-sm hover:shadow-md transition-shadow">
                <div className="p-6">
                  <div className="flex items-start justify-between mb-4">
                    <div>
                      <div className="flex items-center gap-2 mb-1">
                        <h3 className="text-xl font-bold text-gray-900">{lead.name}</h3>
                        {lead.is_real_data && (
                          <span className="px-2 py-0.5 bg-green-100 text-green-700 text-xs font-bold rounded-full">
                            ✓ Real Data
                          </span>
                        )}
                        {lead.is_real_data === false && (
                          <span className="px-2 py-0.5 bg-yellow-100 text-yellow-700 text-xs font-bold rounded-full">
                            ⚠ Unverified
                          </span>
                        )}
                      </div>
                      <div className="flex items-center gap-4 text-sm text-gray-500">
                        <span className="flex items-center gap-1">
                          <MapPin className="w-4 h-4" />
                          {lead.address}
                        </span>
                        <span className="flex items-center gap-1">
                          <Star className="w-4 h-4 text-yellow-400 fill-yellow-400" />
                          {lead.rating} ({lead.reviews})
                        </span>
                        {lead.source && (
                          <span className="text-xs text-gray-400">
                            Source: {lead.source}
                          </span>
                        )}
                      </div>
                    </div>
                    <div className="flex flex-col items-end gap-2">
                      <div className={`px-3 py-1 rounded-full text-sm font-bold ${
                        lead.priority_score >= 70 ? 'bg-green-100 text-green-700' :
                        lead.priority_score >= 40 ? 'bg-yellow-100 text-yellow-700' :
                        'bg-red-100 text-red-700'
                      }`}>
                        Score: {lead.priority_score}
                      </div>
                      {lead.validation_score !== undefined && (
                        <div className="text-xs text-gray-500">
                          Quality: {(lead.validation_score * 100).toFixed(0)}%
                        </div>
                      )}
                    </div>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div className="space-y-3">
                      <div className="flex items-center gap-2 text-sm">
                        <Globe className="w-4 h-4 text-gray-400" />
                        {lead.website ? (
                          <a href={lead.website} target="_blank" rel="noopener noreferrer" className="text-blue-600 hover:underline truncate">
                            {lead.website}
                          </a>
                        ) : (
                          <span className="text-gray-400 italic">No website</span>
                        )}
                      </div>
                      <div className="flex items-center gap-2 text-sm">
                        <Phone className="w-4 h-4 text-gray-400" />
                        <span>{lead.phone || 'No phone'}</span>
                      </div>
                      
                      <div className="mt-4">
                        <h4 className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-2">Detected Needs</h4>
                        <div className="flex flex-wrap gap-2">
                          {lead.needs_profile && Object.entries(lead.needs_profile).map(([key, value]) => (
                            value && (
                              <span key={key} className="px-2 py-1 bg-red-50 text-red-600 text-xs rounded-md border border-red-100 font-medium">
                                {key.replace(/_/g, ' ')}
                              </span>
                            )
                          ))}
                          {lead.needs_profile && !Object.values(lead.needs_profile).some(Boolean) && (
                            <span className="text-xs text-gray-400 italic">No critical needs detected</span>
                          )}
                        </div>
                      </div>
                    </div>

                    <div className="bg-gray-50 rounded-lg p-4 border border-gray-100">
                      <h4 className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-3 flex items-center gap-2">
                        <Mail className="w-3 h-3" />
                        Generated Outreach
                      </h4>
                      {lead.offer && (
                        <div className="space-y-3">
                          <div>
                            <div className="text-xs font-medium text-gray-700 mb-1">Email Subject</div>
                            <div className="text-sm text-gray-900 bg-white p-2 rounded border border-gray-200">
                              {lead.offer.email.split('\n')[0].replace('Subject: ', '')}
                            </div>
                          </div>
                          <div className="text-xs text-gray-500 text-right">
                            Expand to see full script
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </main>
    </div>
  )
}

export default App
