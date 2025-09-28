import React, { useState, useEffect } from 'react';
import { MapPin, Plus, TrendingUp, Users, Star, Search, Target, BarChart3, Globe, Navigation } from 'lucide-react';
import { apiService, LocationData, LocalRankingData, LocalCompetitorData, LocalKeywordData, LocalSEOPerformanceData } from '../services/api';

interface Location extends LocationData {}

interface LocalRanking extends LocalRankingData {}

interface Competitor extends LocalCompetitorData {}

interface KeywordSuggestion extends LocalKeywordData {}

const LocalSEO: React.FC = () => {
  const [locations, setLocations] = useState<Location[]>([]);
  const [selectedLocation, setSelectedLocation] = useState<Location | null>(null);
  const [rankings, setRankings] = useState<LocalRanking[]>([]);
  const [competitors, setCompetitors] = useState<Competitor[]>([]);
  const [keywordSuggestions, setKeywordSuggestions] = useState<KeywordSuggestion[]>([]);
  const [performance, setPerformance] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showAddModal, setShowAddModal] = useState(false);
  const [activeTab, setActiveTab] = useState<'rankings' | 'competitors' | 'keywords'>('rankings');
  const [newLocation, setNewLocation] = useState({
    name: '',
    address: '',
    city: '',
    state: '',
    country: 'USA',
    latitude: 0,
    longitude: 0,
    radius: 15
  });

  useEffect(() => {
    fetchLocations();
  }, []);

  useEffect(() => {
    if (selectedLocation) {
      fetchLocationData(selectedLocation.id!);
    }
  }, [selectedLocation]);

  const fetchLocations = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await apiService.getLocations();
      // Handle the API response structure: { success: true, locations: [...], total: number }
      let data;
      if (response && Array.isArray(response.locations)) {
        data = response.locations;
      } else if (Array.isArray(response)) {
        // Fallback if API returns array directly
        data = response;
      } else {
        data = [];
        console.warn('Unexpected API response format:', response);
      }
      setLocations(data);
      if (data.length > 0 && !selectedLocation) {
        setSelectedLocation(data[0]);
      }
    } catch (error) {
      console.error('Error fetching locations:', error);
      setError('Failed to fetch locations');
      setLocations([]); // Ensure locations is always an array
    } finally {
      setLoading(false);
    }
  };

  const fetchLocationData = async (locationId: number) => {
    setLoading(true);
    setError(null);
    try {
      // Fetch all location-specific data in parallel
      const [rankingsData, competitorsData, keywordsData, performanceData] = await Promise.all([
        apiService.getLocalRankings(locationId),
        apiService.getLocalCompetitors(locationId),
        apiService.getLocalKeywords(locationId),
        apiService.getLocalSEOPerformance(locationId)
      ]);

      setRankings(rankingsData);
      setCompetitors(competitorsData);
      setKeywordSuggestions(keywordsData);
      setPerformance(performanceData);
    } catch (error) {
      console.error('Error fetching location data:', error);
      setError('Failed to fetch location data');
    } finally {
      setLoading(false);
    }
  };

  const handleAddLocation = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newLocation.name || !newLocation.address) {
      setError('Name and address are required');
      return;
    }

    try {
      setLoading(true);
      setError(null);
      
      // For demo purposes, we'll use approximate coordinates for major cities
      // In a real app, you'd use a geocoding service
      const coordinates = getCoordinatesForCity(newLocation.city, newLocation.state);
      
      const locationData = {
        ...newLocation,
        latitude: coordinates.lat,
        longitude: coordinates.lng
      };

      const addedLocation = await apiService.addLocation(locationData);
      setLocations([...locations, addedLocation]);
      setSelectedLocation(addedLocation);
      setShowAddModal(false);
      setNewLocation({
        name: '',
        address: '',
        city: '',
        state: '',
        country: 'USA',
        latitude: 0,
        longitude: 0,
        radius: 15
      });
    } catch (error) {
      console.error('Error adding location:', error);
      setError('Failed to add location');
    } finally {
      setLoading(false);
    }
  };

  // Helper function to get approximate coordinates for demo
  const getCoordinatesForCity = (city: string, state: string) => {
    const cityCoords: { [key: string]: { lat: number; lng: number } } = {
      'new york': { lat: 40.7128, lng: -74.0060 },
      'los angeles': { lat: 34.0522, lng: -118.2437 },
      'chicago': { lat: 41.8781, lng: -87.6298 },
      'houston': { lat: 29.7604, lng: -95.3698 },
      'phoenix': { lat: 33.4484, lng: -112.0740 },
      'philadelphia': { lat: 39.9526, lng: -75.1652 },
      'san antonio': { lat: 29.4241, lng: -98.4936 },
      'san diego': { lat: 32.7157, lng: -117.1611 },
      'dallas': { lat: 32.7767, lng: -96.7970 },
      'san jose': { lat: 37.3382, lng: -121.8863 }
    };
    
    const key = city.toLowerCase();
    return cityCoords[key] || { lat: 40.7128, lng: -74.0060 }; // Default to NYC
  };

  const handleTrackKeyword = async (keyword: string) => {
    if (!selectedLocation) return;
    
    try {
      setLoading(true);
      await apiService.trackLocalRanking(selectedLocation.id!, keyword);
      // Refresh rankings data
      await fetchLocationData(selectedLocation.id!);
    } catch (error) {
      console.error('Error tracking keyword:', error);
      setError('Failed to track keyword');
    } finally {
      setLoading(false);
    }
  };

  const getCompetitionColor = (competition: string) => {
    switch (competition.toLowerCase()) {
      case 'low': return 'text-green-600 bg-green-100';
      case 'medium': return 'text-yellow-600 bg-yellow-100';
      case 'high': return 'text-red-600 bg-red-100';
      default: return 'text-gray-600 bg-gray-100';
    }
  };

  const getRankingColor = (position: number) => {
    if (position <= 3) return 'text-green-600 bg-green-100';
    if (position <= 10) return 'text-yellow-600 bg-yellow-100';
    return 'text-red-600 bg-red-100';
  };

  return (
    <div className="p-6 max-w-7xl mx-auto">
      <div className="mb-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900 flex items-center gap-3">
              <MapPin className="text-blue-600" />
              Local SEO & Geo-Targeting
            </h1>
            <p className="text-gray-600 mt-2">
              Optimize your local search presence and track geo-specific performance
            </p>
          </div>
          <button
            onClick={() => setShowAddModal(true)}
            className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 flex items-center gap-2"
          >
            <Plus size={20} />
            Add Location
          </button>
        </div>
      </div>

      {/* Location Selector */}
      <div className="mb-6">
        <div className="flex flex-wrap gap-2">
          {locations.map((location) => (
            <button
              key={location.id}
              onClick={() => setSelectedLocation(location)}
              className={`px-4 py-2 rounded-lg border transition-colors ${
                selectedLocation?.id === location.id
                  ? 'bg-blue-600 text-white border-blue-600'
                  : 'bg-white text-gray-700 border-gray-300 hover:border-blue-300'
              }`}
            >
              <div className="flex items-center gap-2">
                <Navigation size={16} />
                <div className="text-left">
                  <div className="font-medium">{location.name}</div>
                  <div className="text-xs opacity-75">{location.city}, {location.state}</div>
                </div>
              </div>
            </button>
          ))}
        </div>
      </div>

      {/* Add Location Modal */}
      {showAddModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white p-6 rounded-lg w-full max-w-md">
            <h3 className="text-lg font-semibold mb-4">Add New Location</h3>
            {error && (
              <div className="mb-4 p-3 bg-red-100 border border-red-400 text-red-700 rounded">
                {error}
              </div>
            )}
            <form onSubmit={handleAddLocation} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Location Name *
                </label>
                <input
                  type="text"
                  value={newLocation.name}
                  onChange={(e) => setNewLocation({ ...newLocation, name: e.target.value })}
                  className="w-full p-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  placeholder="e.g., Main Office, Downtown Store"
                  required
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Full Address *
                </label>
                <input
                  type="text"
                  value={newLocation.address}
                  onChange={(e) => setNewLocation({ ...newLocation, address: e.target.value })}
                  className="w-full p-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  placeholder="123 Main St, City, State, ZIP"
                  required
                />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    City
                  </label>
                  <input
                    type="text"
                    value={newLocation.city}
                    onChange={(e) => setNewLocation({ ...newLocation, city: e.target.value })}
                    className="w-full p-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    placeholder="New York"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    State
                  </label>
                  <input
                    type="text"
                    value={newLocation.state}
                    onChange={(e) => setNewLocation({ ...newLocation, state: e.target.value })}
                    className="w-full p-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    placeholder="NY"
                  />
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Search Radius (km)
                </label>
                <input
                  type="number"
                  value={newLocation.radius}
                  onChange={(e) => setNewLocation({ ...newLocation, radius: parseInt(e.target.value) || 15 })}
                  className="w-full p-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  min="1"
                  max="100"
                />
              </div>
              <div className="flex gap-3 mt-6">
                <button
                  type="submit"
                  disabled={loading}
                  className="flex-1 bg-blue-600 text-white py-2 rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {loading ? 'Adding...' : 'Add Location'}
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setShowAddModal(false);
                    setError(null);
                  }}
                  className="flex-1 bg-gray-300 text-gray-700 py-2 rounded-lg hover:bg-gray-400"
                >
                  Cancel
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Error Display */}
      {error && !showAddModal && (
        <div className="mb-6 p-4 bg-red-100 border border-red-400 text-red-700 rounded-lg">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <svg className="h-5 w-5 text-red-400" viewBox="0 0 20 20" fill="currentColor">
                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
              </svg>
            </div>
            <div className="ml-3">
              <p className="text-sm">{error}</p>
            </div>
            <div className="ml-auto pl-3">
              <button
                onClick={() => setError(null)}
                className="inline-flex text-red-400 hover:text-red-600"
              >
                <svg className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                  <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd" />
                </svg>
              </button>
            </div>
          </div>
        </div>
      )}

      {selectedLocation && (
        <>
          {/* Tab Navigation */}
          <div className="mb-6">
            <div className="border-b border-gray-200">
              <nav className="-mb-px flex space-x-8">
                {[
                  { id: 'overview', name: 'Overview', icon: BarChart3 },
                  { id: 'rankings', name: 'Rankings', icon: TrendingUp },
                  { id: 'competitors', name: 'Competitors', icon: Users },
                  { id: 'keywords', name: 'Keywords', icon: Search },
                ].map((tab) => (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id)}
                    className={`py-2 px-1 border-b-2 font-medium text-sm flex items-center gap-2 ${
                      activeTab === tab.id
                        ? 'border-blue-500 text-blue-600'
                        : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                    }`}
                  >
                    <tab.icon size={16} />
                    {tab.name}
                  </button>
                ))}
              </nav>
            </div>
          </div>

          {loading ? (
            <div className="flex items-center justify-center py-12">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
            </div>
          ) : (
            <>
              {/* Overview Tab */}
              {activeTab === 'overview' && (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
                  <div className="bg-white p-6 rounded-lg shadow-sm border">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium text-gray-600">Tracked Keywords</p>
                        <p className="text-2xl font-bold text-gray-900">{rankings.length}</p>
                      </div>
                      <Target className="h-8 w-8 text-blue-600" />
                    </div>
                  </div>
                  <div className="bg-white p-6 rounded-lg shadow-sm border">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium text-gray-600">Avg. Position</p>
                        <p className="text-2xl font-bold text-gray-900">
                          {rankings.length > 0 
                            ? Math.round(rankings.reduce((sum, r) => sum + r.position, 0) / rankings.length)
                            : 0
                          }
                        </p>
                      </div>
                      <TrendingUp className="h-8 w-8 text-green-600" />
                    </div>
                  </div>
                  <div className="bg-white p-6 rounded-lg shadow-sm border">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium text-gray-600">Local Competitors</p>
                        <p className="text-2xl font-bold text-gray-900">{competitors.length}</p>
                      </div>
                      <Users className="h-8 w-8 text-orange-600" />
                    </div>
                  </div>
                  <div className="bg-white p-6 rounded-lg shadow-sm border">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium text-gray-600">Avg. Competitor Rating</p>
                        <p className="text-2xl font-bold text-gray-900">
                          {competitors.length > 0 
                            ? (competitors.reduce((sum, c) => sum + c.rating, 0) / competitors.length).toFixed(1)
                            : '0.0'
                          }
                        </p>
                      </div>
                      <Star className="h-8 w-8 text-yellow-600" />
                    </div>
                  </div>
                </div>
              )}

              {/* Rankings Tab */}
              {activeTab === 'rankings' && (
                <div className="bg-white rounded-lg shadow-sm border">
                  <div className="p-6 border-b border-gray-200">
                    <h3 className="text-lg font-semibold text-gray-900">Local Search Rankings</h3>
                    <p className="text-gray-600">Track your local search positions for targeted keywords</p>
                  </div>
                  {rankings.length === 0 ? (
                    <div className="text-center py-12">
                      <TrendingUp className="mx-auto h-12 w-12 text-gray-400" />
                      <h3 className="mt-2 text-sm font-medium text-gray-900">No rankings tracked yet</h3>
                      <p className="mt-1 text-sm text-gray-500">Start tracking keywords to see your local search rankings.</p>
                    </div>
                  ) : (
                    <div className="overflow-x-auto">
                      <table className="min-w-full divide-y divide-gray-200">
                        <thead className="bg-gray-50">
                          <tr>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                              Keyword
                            </th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                              Position
                            </th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                              Local Pack
                            </th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                              Search Volume
                            </th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                              Last Updated
                            </th>
                          </tr>
                        </thead>
                        <tbody className="bg-white divide-y divide-gray-200">
                          {rankings.map((ranking, index) => (
                            <tr key={index}>
                              <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                                {ranking.keyword}
                              </td>
                              <td className="px-6 py-4 whitespace-nowrap">
                                <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${getRankingColor(ranking.position)}`}>
                                  #{ranking.position}
                                </span>
                              </td>
                              <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                {ranking.local_pack_position ? `#${ranking.local_pack_position}` : 'Not in pack'}
                              </td>
                              <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                {ranking.search_volume.toLocaleString()}
                              </td>
                              <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                                {new Date(ranking.created_at).toLocaleDateString()}
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  )}
                </div>
              )}

              {/* Competitors Tab */}
              {activeTab === 'competitors' && (
                <div className="bg-white rounded-lg shadow-sm border">
                  <div className="p-6 border-b border-gray-200">
                    <h3 className="text-lg font-semibold text-gray-900">Local Competitors</h3>
                    <p className="text-gray-600">Analyze nearby businesses in your area</p>
                  </div>
                  {competitors.length === 0 ? (
                    <div className="text-center py-12">
                      <Users className="mx-auto h-12 w-12 text-gray-400" />
                      <h3 className="mt-2 text-sm font-medium text-gray-900">No competitors found</h3>
                      <p className="mt-1 text-sm text-gray-500">We'll analyze local competitors for this location.</p>
                    </div>
                  ) : (
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 p-6">
                      {competitors.map((competitor, index) => (
                        <div key={index} className="border border-gray-200 rounded-lg p-4">
                          <div className="flex items-start justify-between mb-3">
                            <h4 className="font-semibold text-gray-900">{competitor.name}</h4>
                            <span className="text-sm text-gray-500">{competitor.distance_km}km</span>
                          </div>
                          <p className="text-sm text-gray-600 mb-3">{competitor.address}</p>
                          <div className="flex items-center gap-4 mb-3">
                            <div className="flex items-center gap-1">
                              <Star className="h-4 w-4 text-yellow-400 fill-current" />
                              <span className="text-sm font-medium">{competitor.rating}</span>
                            </div>
                            <span className="text-sm text-gray-500">({competitor.reviews} reviews)</span>
                          </div>
                          {competitor.website && (
                            <a
                              href={competitor.website}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="text-blue-600 hover:text-blue-800 text-sm flex items-center gap-1"
                            >
                              <Globe size={14} />
                              Visit Website
                            </a>
                          )}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}

              {/* Keywords Tab */}
              {activeTab === 'keywords' && (
                <div className="bg-white rounded-lg shadow-sm border">
                  <div className="p-6 border-b border-gray-200">
                    <h3 className="text-lg font-semibold text-gray-900">Local Keyword Suggestions</h3>
                    <p className="text-gray-600">Discover local search opportunities for your business</p>
                  </div>
                  {keywordSuggestions.length === 0 ? (
                    <div className="text-center py-12">
                      <Search className="mx-auto h-12 w-12 text-gray-400" />
                      <h3 className="mt-2 text-sm font-medium text-gray-900">No keyword suggestions yet</h3>
                      <p className="mt-1 text-sm text-gray-500">We'll generate local keyword suggestions for this location.</p>
                    </div>
                  ) : (
                    <div className="overflow-x-auto">
                      <table className="min-w-full divide-y divide-gray-200">
                        <thead className="bg-gray-50">
                          <tr>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                              Keyword
                            </th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                              Search Volume
                            </th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                              Competition
                            </th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                              Local Difficulty
                            </th>
                          </tr>
                        </thead>
                        <tbody className="bg-white divide-y divide-gray-200">
                          {keywordSuggestions.map((suggestion, index) => (
                            <tr key={index}>
                              <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                                {suggestion.keyword}
                              </td>
                              <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                {suggestion.search_volume.toLocaleString()}
                              </td>
                              <td className="px-6 py-4 whitespace-nowrap">
                                <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${getCompetitionColor(suggestion.competition)}`}>
                                  {suggestion.competition}
                                </span>
                              </td>
                              <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                {suggestion.local_difficulty}/100
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  )}
                </div>
              )}
            </>
          )}
        </>
      )}

      {locations.length === 0 && (
        <div className="text-center py-12">
          <MapPin className="mx-auto h-12 w-12 text-gray-400" />
          <h3 className="mt-2 text-sm font-medium text-gray-900">No locations</h3>
          <p className="mt-1 text-sm text-gray-500">Get started by adding your first location.</p>
          <div className="mt-6">
            <button
              onClick={() => setShowAddModal(true)}
              className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 flex items-center gap-2 mx-auto"
            >
              <Plus size={20} />
              Add Location
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default LocalSEO;