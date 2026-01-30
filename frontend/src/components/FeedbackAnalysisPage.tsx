import React, { useState, useEffect } from 'react';
import { BarChart, Bar, PieChart, Pie, Cell, RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { TrendingUp, TrendingDown, AlertTriangle, CheckCircle, Download, Filter, RefreshCw, Search, ArrowLeft, Activity, Package } from 'lucide-react';

interface SentimentOverview {
  positive: { count: number; percentage: number };
  negative: { count: number; percentage: number };
  neutral: { count: number; percentage: number };
}

interface ThemeSentiment {
  theme: string;
  sentiment_score: number;
  positive_mentions: number;
  negative_mentions: number;
}

interface TopDriver {
  theme: string;
  impact_level?: string;
  frequency?: number;
  mentions?: number;
  count?: number;
  percentage?: number;
}

interface PainPoint {
  theme: string;
  frequency?: number;
  mentions?: number;
  count?: number;
  percentage?: number;
  affected_products?: string[];
}

interface ProductRisk {
  product: string;
  risk_score: number;
  key_issues: string[];
}

interface ManagementAction {
  area: string;
  action: string;
  priority: string;
  expected_impact: string;
}

interface Meta {
  category: string;
  brands: string[];
  products_analyzed: number;
  total_feedback: number;
}

interface AnalysisReport {
  sentiment_overview: SentimentOverview;
  theme_sentiment: ThemeSentiment[];
  top_positive_drivers: TopDriver[];
  top_negative_pain_points: PainPoint[];
  product_risk_analysis: ProductRisk[];
  management_actions: ManagementAction[];
  meta: Meta;
}

interface AnalyticsData {
  category: string;
  analysis_report: AnalysisReport;
}

interface FeedbackAnalysisPageProps {
  onBack?: () => void;
}

export const FeedbackAnalysisPage: React.FC<FeedbackAnalysisPageProps> = ({ onBack }) => {
  const [data, setData] = useState<AnalyticsData | null>(null);
  const [loading, setLoading] = useState(true);
  const [selectedCategory, setSelectedCategory] = useState('Electronics');
  const [selectedBrand, setSelectedBrand] = useState('all');
  const [lastUpdated, setLastUpdated] = useState(new Date());
  const [availableBrands, setAvailableBrands] = useState<string[]>([]);

  // Fetch available brands from feedback data
  const fetchAvailableBrands = async () => {
    try {
      const response = await fetch('http://127.0.0.1:8000/feedback');
      if (response.ok) {
        const feedbackData = await response.json();
        const brands = [...new Set(feedbackData.map((item: any) => item.brand).filter(Boolean))];
        setAvailableBrands(brands as string[]);
        console.log('Available brands:', brands);
      }
    } catch (error) {
      console.error('Error fetching brands:', error);
    }
  };

  useEffect(() => {
    fetchAvailableBrands();
  }, []);

  const fetchData = async (category: string, brand: string) => {
    try {
      setLoading(true);
      let url = '';

      if (brand && brand !== 'all') {
        url = `http://127.0.0.1:8000/analyze/management/${brand}`;
      } else {
        url = `http://127.0.0.1:8000/analyze/management/category/${category}`;
      }

      console.log('Fetching from:', url);
      const response = await fetch(url, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        }
      });

      if (!response.ok) {
        const errorText = await response.text();
        console.error('API Error:', response.status, errorText);
        throw new Error(`Failed to fetch data: ${response.status}`);
      }
      
      const jsonData = await response.json();
      console.log('=== API Response ===');
      console.log('Raw response:', jsonData);
      console.log('Has analysis_report:', !!jsonData.analysis_report);
      
      // Check if response has the expected structure
      if (!jsonData.analysis_report) {
        console.error('Missing analysis_report in response');
        console.log('Available keys:', Object.keys(jsonData));
      }
      
      setData(jsonData);
      setLoading(false);
      setLastUpdated(new Date());
    } catch (error) {
      console.error("Error fetching data:", error);
      // Set data to null to trigger error screen
      setData(null);
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData(selectedCategory, selectedBrand);
  }, [selectedCategory, selectedBrand]);

  const handleSearch = () => {
    fetchData(selectedCategory, selectedBrand);
  };

  const handleRefresh = () => {
    fetchData(selectedCategory, selectedBrand);
  };

  const exportToPDF = () => {
    alert('Exporting to PDF... (This would trigger actual PDF generation in production)');
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen bg-gradient-to-br from-slate-50 to-blue-50">
        <div className="text-center">
          <div className="w-16 h-16 border-4 border-slate-200 border-t-blue-600 rounded-full animate-spin mx-auto mb-4"></div>
          <p className="text-slate-600 text-lg font-medium">Analyzing feedback data...</p>
          <p className="text-slate-500 text-sm mt-2">This may take a few moments</p>
        </div>
      </div>
    );
  }

  if (!data || !data.analysis_report) {
    console.error('Data structure check failed:');
    console.error('data:', data);
    console.error('data.analysis_report:', data?.analysis_report);
    
    return (
      <div className="flex items-center justify-center h-screen bg-gradient-to-br from-slate-50 to-blue-50">
        <div className="text-center bg-white p-8 rounded-xl shadow-lg max-w-md">
          <AlertTriangle className="mx-auto mb-4 text-red-500" size={48} />
          <p className="text-slate-800 text-xl font-bold mb-2">Failed to Load Analytics</p>
          <p className="text-slate-600 text-sm mb-4">Unable to fetch analytics data from the server</p>
          <button 
            onClick={handleRefresh} 
            className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors font-medium flex items-center gap-2 mx-auto"
          >
            <RefreshCw size={18} />
            Retry
          </button>
        </div>
      </div>
    );
  }

  const report = data.analysis_report;
  
  console.log('=== DATA STRUCTURE DEBUG ===');
  console.log('Full data:', data);
  console.log('Report:', report);
  console.log('Sentiment overview:', report.sentiment_overview);
  console.log('Theme sentiment:', report.theme_sentiment);

  // Calculate health score - using the original working logic
  const healthScore = report.sentiment_overview && report.theme_sentiment && report.theme_sentiment.length > 0 ? Math.round(
    (report.sentiment_overview.positive.percentage * 0.6) +
    (report.theme_sentiment.reduce((acc: number, t: ThemeSentiment) => acc + t.sentiment_score, 0) / report.theme_sentiment.length * 0.4)
  ) : 0;
  
  console.log('Calculated health score:', healthScore);

  const sentimentPieData = report.sentiment_overview ? [
    { name: 'Positive', value: report.sentiment_overview.positive.count, percentage: report.sentiment_overview.positive.percentage },
    { name: 'Negative', value: report.sentiment_overview.negative.count, percentage: report.sentiment_overview.negative.percentage },
    { name: 'Neutral', value: report.sentiment_overview.neutral.count, percentage: report.sentiment_overview.neutral.percentage }
  ] : [];

  const COLORS = {
    positive: '#10b981',
    negative: '#ef4444',
    neutral: '#94a3b8',
    high: '#dc2626',
    medium: '#f59e0b',
    low: '#22c55e'
  };

  // Transform theme sentiment data for radar chart - normalize scores
  const radarData = report.theme_sentiment ? report.theme_sentiment.map((theme) => ({
    theme: theme.theme,
    score: Math.max(0, (theme.sentiment_score + 100) / 2), // Normalize from -100-100 to 0-100
    fullMark: 100
  })) : [];

  const getRiskColor = (score: number) => {
    if (score > 60) return '#ef4444';
    if (score > 30) return '#f59e0b';
    return '#22c55e';
  };

  const getRiskLevel = (score: number) => {
    if (score > 60) return 'High';
    if (score > 30) return 'Medium';
    return 'Low';
  };

  const getRiskTextColor = (score: number) => {
    if (score > 60) return 'text-red-700';
    if (score > 30) return 'text-yellow-700';
    return 'text-green-700';
  };

  // Helper function to get mention count from driver/pain point
  const getMentionCount = (item: TopDriver | PainPoint): number => {
    return item.count || item.frequency || item.mentions || 0;
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-slate-100 p-6">
      <div className="max-w-7xl mx-auto">

        {/* Header */}
        <div className="bg-white rounded-xl shadow-lg p-6 mb-6 border border-slate-200">
          {onBack && (
            <button
              onClick={onBack}
              className="flex items-center gap-2 text-blue-600 hover:text-blue-700 mb-4 transition-colors font-medium"
            >
              <ArrowLeft className="w-4 h-4" />
              Back to Admin Dashboard
            </button>
          )}
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <h1 className="text-3xl font-bold text-slate-800 mb-2 flex items-center gap-3">
                <Activity className="text-blue-600" size={32} />
                Management Analytics Dashboard
              </h1>
              <p className="text-slate-600">
                {selectedBrand !== 'all' ? `Brand: ${selectedBrand}` : `Category: ${report.meta?.category || selectedCategory}`} • 
                <span className="ml-2 text-sm">Last Updated: {lastUpdated.toLocaleTimeString()}</span>
              </p>
            </div>

            <div className="flex gap-3 flex-wrap items-center">
              <select
                value={selectedCategory}
                onChange={(e) => setSelectedCategory(e.target.value)}
                className="px-4 py-2 border border-slate-300 rounded-lg text-sm outline-none cursor-pointer bg-white hover:border-blue-400 transition-colors"
              >
                <option value="Electronics">Electronics</option>
                <option value="Appliances">Appliances</option>
                <option value="Furniture">Furniture</option>
                <option value="Wearables">Wearables</option>
                <option value="Home Appliances">Home Appliances</option>
                <option value="apparel">Apparel</option>
                <option value="books">Books</option>
                <option value="beauty">Beauty</option>
                <option value="sports">Sports</option>
              </select>

              <select
                value={selectedBrand}
                onChange={(e) => setSelectedBrand(e.target.value)}
                className="px-4 py-2 border border-slate-300 rounded-lg text-sm outline-none cursor-pointer bg-white hover:border-blue-400 transition-colors"
              >
                <option value="all">All Brands</option>
                {availableBrands.map((brand) => (
                  <option key={brand} value={brand}>{brand}</option>
                ))}
              </select>

              <button 
                onClick={handleSearch} 
                className="px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 flex items-center gap-2 text-sm font-medium transition-all hover:shadow-md"
              >
                <Search size={18} />
                Search
              </button>

              <button 
                onClick={handleRefresh} 
                className="p-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 flex items-center justify-center transition-all hover:shadow-md"
              >
                <RefreshCw size={20} />
              </button>

              <button 
                onClick={exportToPDF} 
                className="p-2 bg-green-600 text-white rounded-lg hover:bg-green-700 flex items-center justify-center transition-all hover:shadow-md"
              >
                <Download size={20} />
              </button>
            </div>
          </div>
        </div>

        {/* Critical Alerts */}
        {report.product_risk_analysis && report.product_risk_analysis.some(p => p.risk_score > 60) && (
          <div className="bg-red-50 border-l-4 border-red-500 rounded-lg p-5 mb-6 shadow-md">
            <div className="flex items-center gap-3">
              <AlertTriangle className="text-red-600 flex-shrink-0 animate-pulse" size={28} />
              <div>
                <h3 className="font-bold text-red-800 mb-1 text-lg">🚨 Critical Alert</h3>
                <p className="text-red-700 font-medium">
                  {report.product_risk_analysis.filter(p => p.risk_score > 60).length} high-risk product{report.product_risk_analysis.filter(p => p.risk_score > 60).length !== 1 ? 's' : ''} require{report.product_risk_analysis.filter(p => p.risk_score > 60).length === 1 ? 's' : ''} immediate attention
                </p>
              </div>
            </div>
          </div>
        )}

        {/* DEBUG INFO - Remove this after fixing */}
        {/* <div className="bg-blue-50 border-l-4 border-blue-500 rounded-lg p-4 mb-6 text-xs font-mono">
          <p className="font-bold mb-2">DEBUG INFO:</p>
          <p>Health Score: {healthScore}</p>
          <p>Positive %: {report.sentiment_overview?.positive?.percentage || 'N/A'}</p>
          <p>Theme Sentiment Length: {report.theme_sentiment?.length || 0}</p>
          <p>Data Structure: {data ? '✓' : '✗'}, Analysis Report: {data?.analysis_report ? '✓' : '✗'}</p>
        </div> */}

        {/* KPI Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-6">
          {/* Overall Health Score */}
          <div className={`rounded-xl shadow-lg p-6 text-blue transform transition-all hover:scale-105 ${
            healthScore >= 70 
              ? 'bg-gradient-to-br from-green-500 to-green-700 border-2 border-green-300' 
              : healthScore >= 50
              ? 'bg-gradient-to-br from-yellow-500 to-yellow-700 border-2 border-yellow-300'
              : 'bg-gradient-to-br from-red-500 to-red-700 border-2 border-red-300'
          }`}>
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-sm font-semibold opacity-90 uppercase tracking-wide">Overall Health</h3>
              {healthScore >= 70 ? (
                <TrendingUp size={24} className="animate-bounce" />
              ) : healthScore >= 50 ? (
                <Activity size={24} />
              ) : (
                <TrendingDown size={24} className="animate-bounce" />
              )}
            </div>
            <p className="text-5xl font-bold mb-2">{healthScore}</p>
            <p className="text-sm opacity-90 mb-4">out of 100</p>
            <div className="bg-white bg-opacity-20 rounded-full h-3 overflow-hidden">
              <div 
                className="bg-white h-3 rounded-full transition-all duration-1000 ease-out shadow-lg" 
                style={{ width: `${healthScore}%` }}
              ></div>
            </div>
            <p className="text-xs mt-2 opacity-75 font-semibold">
              {healthScore >= 70 ? '✓ Excellent Performance' : healthScore >= 50 ? '⚠ Needs Attention' : '✗ Critical Issues'}
            </p>
          </div>

          {/* Positive Sentiment */}
          <div className="bg-white rounded-xl shadow-lg p-6 border-l-4 border-green-500 transform transition-all hover:scale-105 hover:shadow-xl">
            <div className="flex items-center justify-between mb-2">
              <h3 className="text-sm font-semibold text-slate-600 uppercase tracking-wide">Positive Sentiment</h3>
              <CheckCircle className="text-green-500" size={24} />
            </div>
            <p className="text-5xl font-bold text-slate-800 mb-2">
              {report.sentiment_overview.positive.percentage.toFixed(1)}%
            </p>
            <p className="text-sm text-slate-600">
              {report.sentiment_overview.positive.count} of {
                report.sentiment_overview.positive.count + 
                report.sentiment_overview.neutral.count + 
                report.sentiment_overview.negative.count
              } reviews
            </p>
            <div className="mt-3 bg-green-100 rounded-full h-2">
              <div 
                className="bg-green-500 h-2 rounded-full transition-all duration-1000"
                style={{ width: `${report.sentiment_overview.positive.percentage}%` }}
              ></div>
            </div>
          </div>

          {/* Products Analyzed */}
          <div className="bg-white rounded-xl shadow-lg p-6 border-l-4 border-purple-500 transform transition-all hover:scale-105 hover:shadow-xl">
            <div className="flex items-center justify-between mb-2">
              <h3 className="text-sm font-semibold text-slate-600 uppercase tracking-wide">Products Analyzed</h3>
              <Filter className="text-purple-500" size={24} />
            </div>
            <p className="text-5xl font-bold text-slate-800 mb-2">{report.meta.products_analyzed}</p>
            <p className="text-sm text-slate-600">{report.meta.total_feedback} total feedback items</p>
            <p className="text-xs text-slate-500 mt-2">
              Brands: {report.meta.brands.slice(0, 3).join(', ')}{report.meta.brands.length > 3 ? '...' : ''}
            </p>
          </div>

          {/* High-Risk Products */}
          <div className="bg-white rounded-xl shadow-lg p-6 border-l-4 border-red-500 transform transition-all hover:scale-105 hover:shadow-xl">
            <div className="flex items-center justify-between mb-2">
              <h3 className="text-sm font-semibold text-slate-600 uppercase tracking-wide">High-Risk Products</h3>
              <AlertTriangle className="text-red-500" size={24} />
            </div>
            <p className="text-5xl font-bold text-slate-800 mb-2">
              {report.product_risk_analysis ? report.product_risk_analysis.filter(p => p.risk_score > 60).length : 0}
            </p>
            <p className="text-sm text-slate-600">Require immediate action</p>
            {report.product_risk_analysis && report.product_risk_analysis.length > 0 && (
              <p className="text-xs text-slate-500 mt-2">
                Total at-risk: {report.product_risk_analysis.filter(p => p.risk_score > 30).length} products
              </p>
            )}
          </div>
        </div>

        {/* Charts Row */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
          {/* Sentiment Distribution */}
          <div className="bg-white rounded-xl shadow-lg p-6 border border-slate-200">
            <h2 className="text-xl font-bold text-slate-800 mb-4 flex items-center gap-2">
              📊 Sentiment Distribution
            </h2>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={sentimentPieData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={(entry) => `${entry.name}: ${entry.percentage.toFixed(1)}%`}
                  outerRadius={100}
                  fill="#8884d8"
                  dataKey="value"
                >
                  <Cell fill={COLORS.positive} />
                  <Cell fill={COLORS.negative} />
                  <Cell fill={COLORS.neutral} />
                </Pie>
                <Tooltip formatter={(value: any) => `${value} reviews`} />
              </PieChart>
            </ResponsiveContainer>
            <div className="flex justify-center gap-6 mt-4">
              <div className="flex items-center gap-2">
                <div className="w-4 h-4 rounded-full" style={{ backgroundColor: COLORS.positive }}></div>
                <span className="text-sm text-slate-600 font-medium">Positive</span>
              </div>
              <div className="flex items-center gap-2">
                <div className="w-4 h-4 rounded-full" style={{ backgroundColor: COLORS.negative }}></div>
                <span className="text-sm text-slate-600 font-medium">Negative</span>
              </div>
              <div className="flex items-center gap-2">
                <div className="w-4 h-4 rounded-full" style={{ backgroundColor: COLORS.neutral }}></div>
                <span className="text-sm text-slate-600 font-medium">Neutral</span>
              </div>
            </div>
          </div>

          {/* Theme Performance Radar */}
          <div className="bg-white rounded-xl shadow-lg p-6 border border-slate-200">
            <h2 className="text-xl font-bold text-slate-800 mb-4 flex items-center gap-2">
              🎯 Theme Performance
            </h2>
            <ResponsiveContainer width="100%" height={300}>
              <RadarChart data={radarData}>
                <PolarGrid stroke="#cbd5e1" />
                <PolarAngleAxis dataKey="theme" tick={{ fill: '#475569', fontSize: 12 }} />
                <PolarRadiusAxis angle={90} domain={[0, 100]} tick={{ fill: '#64748b' }} />
                <Radar 
                  name="Sentiment Score" 
                  dataKey="score" 
                  stroke="#3b82f6" 
                  fill="#3b82f6" 
                  fillOpacity={0.6} 
                  strokeWidth={2}
                />
                <Tooltip />
              </RadarChart>
            </ResponsiveContainer>
            <p className="text-xs text-center text-slate-500 mt-2">
              Scores normalized from -100 to 100 scale
            </p>
          </div>
        </div>

        {/* Theme Sentiment Bar Chart */}
        <div className="bg-white rounded-xl shadow-lg p-6 mb-6 border border-slate-200">
          <h2 className="text-xl font-bold text-slate-800 mb-4 flex items-center gap-2">
            📈 Theme Sentiment Analysis
          </h2>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={report.theme_sentiment}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis dataKey="theme" tick={{ fill: '#475569' }} />
              <YAxis tick={{ fill: '#64748b' }} />
              <Tooltip 
                contentStyle={{ backgroundColor: '#fff', border: '1px solid #e2e8f0', borderRadius: '8px' }}
              />
              <Legend />
              <Bar dataKey="positive_mentions" fill="#10b981" name="Positive Mentions" radius={[8, 8, 0, 0]} />
              <Bar dataKey="negative_mentions" fill="#ef4444" name="Negative Mentions" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* What's Working vs What's Broken */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
          {/* Top Positive Drivers */}
          <div className="bg-gradient-to-br from-green-50 to-green-100 rounded-xl shadow-lg p-6 border-2 border-green-200">
            <h2 className="text-2xl font-bold text-green-800 mb-4 flex items-center gap-2">
              <CheckCircle size={28} />
              ✅ Top Positive Drivers
            </h2>
            <div className="space-y-3">
              {report.top_positive_drivers && report.top_positive_drivers.length > 0 ? (
                report.top_positive_drivers.map((driver, idx) => {
                  const mentionCount = getMentionCount(driver);
                  const maxMentions = Math.max(...report.top_positive_drivers.map(d => getMentionCount(d)));
                  const percentage = maxMentions > 0 ? (mentionCount / maxMentions) * 100 : 0;
                  
                  return (
                    <div key={idx} className="bg-white rounded-lg p-4 shadow-md border-2 border-green-100 hover:border-green-300 transition-all hover:shadow-lg">
                      <div className="flex items-center justify-between mb-3">
                        <h3 className="font-bold text-slate-800 text-lg">{driver.theme}</h3>
                        <span className="px-3 py-1 rounded-full text-sm font-bold bg-green-500 text-white shadow-sm">
                          #{idx + 1}
                        </span>
                      </div>
                      <div className="flex items-center gap-3 mb-2">
                        <div className="flex-1 bg-green-200 rounded-full h-3 overflow-hidden shadow-inner">
                          <div 
                            className="bg-gradient-to-r from-green-500 to-green-600 h-3 rounded-full transition-all duration-1000"
                            style={{ width: `${percentage}%` }}
                          ></div>
                        </div>
                        <span className="text-sm font-bold text-slate-700 min-w-[80px] text-right">
                          {mentionCount} mention{mentionCount !== 1 ? 's' : ''}
                        </span>
                      </div>
                      {driver.impact_level && (
                        <span className={`inline-block px-2 py-1 rounded-full text-xs font-semibold ${
                          driver.impact_level === 'high' ? 'bg-green-200 text-green-800' : 'bg-blue-200 text-blue-800'
                        }`}>
                          {driver.impact_level.toUpperCase()} IMPACT
                        </span>
                      )}
                    </div>
                  );
                })
              ) : (
                <div className="bg-white rounded-lg p-6 shadow-sm border-2 border-green-100 text-center">
                  <p className="text-slate-600">No positive drivers data available</p>
                </div>
              )}
            </div>
          </div>

          {/* Top Pain Points */}
          <div className="bg-gradient-to-br from-red-50 to-red-100 rounded-xl shadow-lg p-6 border-2 border-red-200">
            <h2 className="text-2xl font-bold text-red-800 mb-4 flex items-center gap-2">
              <AlertTriangle size={28} />
              ⚠️ Top Pain Points
            </h2>
            <div className="space-y-3">
              {report.top_negative_pain_points && report.top_negative_pain_points.length > 0 ? (
                report.top_negative_pain_points.map((pain, idx) => {
                  const mentionCount = getMentionCount(pain);
                  const maxMentions = Math.max(...report.top_negative_pain_points.map(p => getMentionCount(p)));
                  const percentage = maxMentions > 0 ? (mentionCount / maxMentions) * 100 : 0;
                  
                  return (
                    <div key={idx} className="bg-white rounded-lg p-4 shadow-md border-2 border-red-100 hover:border-red-300 transition-all hover:shadow-lg">
                      <div className="flex items-center justify-between mb-3">
                        <h3 className="font-bold text-slate-800 text-lg">{pain.theme}</h3>
                        <span className="px-3 py-1 rounded-full text-sm font-bold bg-red-500 text-white shadow-sm">
                          #{idx + 1}
                        </span>
                      </div>
                      <div className="flex items-center gap-3 mb-2">
                        <div className="flex-1 bg-red-200 rounded-full h-3 overflow-hidden shadow-inner">
                          <div 
                            className="bg-gradient-to-r from-red-500 to-red-600 h-3 rounded-full transition-all duration-1000"
                            style={{ width: `${percentage}%` }}
                          ></div>
                        </div>
                        <span className="text-sm font-bold text-slate-700 min-w-[80px] text-right">
                          {mentionCount} mention{mentionCount !== 1 ? 's' : ''}
                        </span>
                      </div>
                      {pain.affected_products && pain.affected_products.length > 0 ? (
                        <div className="mt-3">
                          <p className="text-xs text-slate-600 mb-2 font-semibold">Affected Products:</p>
                          <div className="flex flex-wrap gap-2">
                            {pain.affected_products.map((product, pidx) => (
                              <span key={pidx} className="px-2 py-1 bg-red-200 text-red-900 text-xs rounded-full font-medium">
                                {product}
                              </span>
                            ))}
                          </div>
                        </div>
                      ) : (
                        <div className="mt-2 text-xs text-slate-500 italic">
                          No specific product data available
                        </div>
                      )}
                    </div>
                  );
                })
              ) : (
                <div className="bg-white rounded-lg p-6 shadow-sm border-2 border-red-100 text-center">
                  <p className="text-slate-600">No pain points data available</p>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Product Risk Analysis */}
        {report.product_risk_analysis && report.product_risk_analysis.length > 0 && (
          <div className="bg-white rounded-xl shadow-lg p-6 mb-6 border border-slate-200">
            <h2 className="text-2xl font-bold text-slate-800 mb-6 flex items-center gap-2">
              <Package size={28} className="text-blue-600" />
              🔍 Product Risk Analysis
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
              {report.product_risk_analysis.map((risk, idx) => {
                const riskLevel = getRiskLevel(risk.risk_score);
                const bgColor = risk.risk_score > 60 
                  ? 'bg-red-50 border-red-300' 
                  : risk.risk_score > 30 
                  ? 'bg-yellow-50 border-yellow-300' 
                  : 'bg-green-50 border-green-300';
                
                return (
                  <div 
                    key={idx} 
                    className={`rounded-xl p-6 border-2 shadow-md hover:shadow-xl transition-all ${bgColor}`}
                  >
                    <div className="flex items-start justify-between mb-4">
                      <div className="flex-1 pr-3">
                        <h3 className="font-bold text-slate-900 text-xl mb-3 leading-tight break-words">
                          {risk.product}
                        </h3>
                        <span className={`inline-block px-3 py-1 rounded-full text-xs font-bold shadow-sm ${
                          riskLevel === 'High' 
                            ? 'bg-red-600 text-white' 
                            : riskLevel === 'Medium'
                            ? 'bg-yellow-600 text-white'
                            : 'bg-green-600 text-white'
                        }`}>
                          {riskLevel.toUpperCase()} RISK
                        </span>
                      </div>
                      <div 
                        className="w-20 h-20 rounded-full flex items-center justify-center font-bold text-2xl shadow-lg flex-shrink-0" 
                        style={{ backgroundColor: getRiskColor(risk.risk_score), color: 'white' }}
                      >
                        {risk.risk_score}
                      </div>
                    </div>
                    <div className="bg-white rounded-lg p-4 shadow-sm">
                      <p className="text-sm font-bold text-slate-700 mb-3 flex items-center gap-2">
                        <AlertTriangle size={16} className="text-red-500" />
                        Key Issues:
                      </p>
                      <ul className="space-y-2">
                        {risk.key_issues.map((issue, iidx) => (
                          <li key={iidx} className="text-sm text-slate-700 flex items-start gap-2">
                            <span className="text-red-500 font-bold mt-0.5 flex-shrink-0">•</span>
                            <span className="flex-1">{issue}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* Management Actions - Priority Board */}
        {report.management_actions && report.management_actions.length > 0 && (
          <div className="bg-white rounded-xl shadow-lg p-6 mb-6 border border-slate-200">
            <h2 className="text-2xl font-bold text-slate-800 mb-6 flex items-center gap-2">
              🎯 Priority Action Items
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {/* High Priority */}
              <div>
                <h3 className="font-bold text-red-900 mb-4 text-center py-3 bg-gradient-to-r from-red-500 to-red-600 text-black rounded-lg shadow-md text-lg">
                  🔴 HIGH PRIORITY
                </h3>
                <div className="space-y-4">
                  {report.management_actions.filter(a => a.priority === 'high').length > 0 ? (
                    report.management_actions.filter(a => a.priority === 'high').map((action, idx) => (
                      <div key={idx} className="bg-red-50 rounded-lg p-5 border-l-4 border-red-600 shadow-md hover:shadow-lg transition-all">
                        <h4 className="font-bold text-slate-900 mb-3 text-lg flex items-center gap-2">
                          <span className="w-6 h-6 rounded-full bg-red-600 text-white flex items-center justify-center text-xs font-bold flex-shrink-0">
                            {idx + 1}
                          </span>
                          <span className="flex-1">{action.area}</span>
                        </h4>
                        <p className="text-sm text-slate-700 mb-3 leading-relaxed">{action.action}</p>
                        <div className="bg-white rounded-lg p-3 mt-3 border border-red-200">
                          <p className="text-xs text-slate-600">
                            <strong className="text-red-700">Expected Impact:</strong>
                            <br />
                            <span className="text-slate-700">{action.expected_impact}</span>
                          </p>
                        </div>
                      </div>
                    ))
                  ) : (
                    <div className="bg-red-50 rounded-lg p-5 border-2 border-red-200 text-center">
                      <CheckCircle className="mx-auto mb-2 text-green-500" size={32} />
                      <p className="text-slate-600 text-sm">No high priority actions needed</p>
                    </div>
                  )}
                </div>
              </div>

              {/* Medium Priority */}
              <div>
                <h3 className="font-bold text-yellow-900 mb-4 text-center py-3 bg-gradient-to-r from-yellow-500 to-yellow-600 text-black rounded-lg shadow-md text-lg">
                  🟡 MEDIUM PRIORITY
                </h3>
                <div className="space-y-4">
                  {report.management_actions.filter(a => a.priority === 'medium').length > 0 ? (
                    report.management_actions.filter(a => a.priority === 'medium').map((action, idx) => (
                      <div key={idx} className="bg-yellow-50 rounded-lg p-5 border-l-4 border-yellow-600 shadow-md hover:shadow-lg transition-all">
                        <h4 className="font-bold text-slate-900 mb-3 text-lg flex items-center gap-2">
                          <span className="w-6 h-6 rounded-full bg-yellow-600 text-white flex items-center justify-center text-xs font-bold flex-shrink-0">
                            {idx + 1}
                          </span>
                          <span className="flex-1">{action.area}</span>
                        </h4>
                        <p className="text-sm text-slate-700 mb-3 leading-relaxed">{action.action}</p>
                        <div className="bg-white rounded-lg p-3 mt-3 border border-yellow-200">
                          <p className="text-xs text-slate-600">
                            <strong className="text-yellow-700">Expected Impact:</strong>
                            <br />
                            <span className="text-slate-700">{action.expected_impact}</span>
                          </p>
                        </div>
                      </div>
                    ))
                  ) : (
                    <div className="bg-yellow-50 rounded-lg p-5 border-2 border-yellow-200 text-center">
                      <CheckCircle className="mx-auto mb-2 text-green-500" size={32} />
                      <p className="text-slate-600 text-sm">No medium priority actions needed</p>
                    </div>
                  )}
                </div>
              </div>

              {/* Low Priority */}
              <div>
                <h3 className="font-bold text-green-900 mb-4 text-center py-3 bg-gradient-to-r from-green-500 to-green-600 text-black rounded-lg shadow-md text-lg">
                  🟢 LOW PRIORITY
                </h3>
                <div className="space-y-4">
                  {report.management_actions.filter(a => a.priority === 'low').length > 0 ? (
                    report.management_actions.filter(a => a.priority === 'low').map((action, idx) => (
                      <div key={idx} className="bg-green-50 rounded-lg p-5 border-l-4 border-green-600 shadow-md hover:shadow-lg transition-all">
                        <h4 className="font-bold text-slate-900 mb-3 text-lg flex items-center gap-2">
                          <span className="w-6 h-6 rounded-full bg-green-600 text-white flex items-center justify-center text-xs font-bold flex-shrink-0">
                            {idx + 1}
                          </span>
                          <span className="flex-1">{action.area}</span>
                        </h4>
                        <p className="text-sm text-slate-700 mb-3 leading-relaxed">{action.action}</p>
                        <div className="bg-white rounded-lg p-3 mt-3 border border-green-200">
                          <p className="text-xs text-slate-600">
                            <strong className="text-green-700">Expected Impact:</strong>
                            <br />
                            <span className="text-slate-700">{action.expected_impact}</span>
                          </p>
                        </div>
                      </div>
                    ))
                  ) : (
                    <div className="bg-green-50 rounded-lg p-5 border-2 border-green-200 text-center">
                      <CheckCircle className="mx-auto mb-2 text-green-500" size={32} />
                      <p className="text-slate-600 text-sm">No low priority actions needed</p>
                    </div>
                  )}
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Footer */}
        <div className="text-center text-slate-500 text-sm mt-8 pb-4">
          <p className="font-medium">Dashboard v2.0 • Powered by Advanced AI Analytics • © {new Date().getFullYear()}</p>
          <p className="text-xs mt-1 text-slate-400">Real-time feedback analysis and insights</p>
        </div>
      </div>
    </div>
  );
};

export default FeedbackAnalysisPage;
