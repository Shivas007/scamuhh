import React, { useState, useEffect } from "react";
import { BrowserRouter, Routes, Route, Link } from "react-router-dom";
import axios from "axios";
import { 
  BarChart, Bar, LineChart, Line, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer 
} from "recharts";
import { 
  FaShieldAlt, FaExclamationTriangle, FaCheckCircle, FaChartBar, 
  FaFileAlt, FaSun, FaMoon, FaGithub, FaPhone, FaEnvelope, FaLink
} from "react-icons/fa";
import "./App.css";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Theme colors
const COLORS = ['#EF4444', '#10B981', '#3B82F6', '#F59E0B', '#8B5CF6'];

// ===== COMPONENTS =====

const ThemeToggle = ({ theme, setTheme }) => {
  const toggleTheme = () => {
    const newTheme = theme === 'dark' ? 'light' : 'dark';
    setTheme(newTheme);
    document.documentElement.classList.toggle('dark');
  };

  return (
    <button
      onClick={toggleTheme}
      className="p-2 rounded-lg bg-gray-200 dark:bg-gray-700 hover:bg-gray-300 dark:hover:bg-gray-600 transition"
      data-testid="theme-toggle"
    >
      {theme === 'dark' ? <FaSun className="text-yellow-400" /> : <FaMoon className="text-gray-700" />}
    </button>
  );
};

const Navbar = ({ theme, setTheme }) => {
  return (
    <nav className="bg-white dark:bg-gray-800 shadow-lg">
      <div className="container mx-auto px-6 py-4">
        <div className="flex items-center justify-between">
          <Link to="/" className="flex items-center space-x-2">
            <FaShieldAlt className="text-3xl text-blue-600 dark:text-blue-400" />
            <span className="text-2xl font-bold text-gray-800 dark:text-white">
              ScamGuard AI
            </span>
          </Link>
          
          <div className="flex items-center space-x-6">
            <Link 
              to="/" 
              className="text-gray-600 dark:text-gray-300 hover:text-blue-600 dark:hover:text-blue-400 font-medium transition"
              data-testid="nav-home"
            >
              Detector
            </Link>
            <Link 
              to="/analytics" 
              className="text-gray-600 dark:text-gray-300 hover:text-blue-600 dark:hover:text-blue-400 font-medium transition"
              data-testid="nav-analytics"
            >
              Analytics
            </Link>
            <Link 
              to="/reports" 
              className="text-gray-600 dark:text-gray-300 hover:text-blue-600 dark:hover:text-blue-400 font-medium transition"
              data-testid="nav-reports"
            >
              Reports
            </Link>
            <ThemeToggle theme={theme} setTheme={setTheme} />
          </div>
        </div>
      </div>
    </nav>
  );
};

const ScamDetector = () => {
  const [text, setText] = useState("");
  const [category, setCategory] = useState("general");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const detectScam = async () => {
    if (!text.trim()) {
      setError("Please enter text to analyze");
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const response = await axios.post(`${API}/predict`, {
        text: text,
        category: category
      });
      setResult(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to analyze. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 dark:from-gray-900 dark:to-gray-800 py-12 px-4">
      <div className="container mx-auto max-w-4xl">
        {/* Hero Section */}
        <div className="text-center mb-12">
          <h1 className="text-5xl font-extrabold text-gray-900 dark:text-white mb-4" data-testid="hero-title">
            🛡️ AI-Powered Scam Detection
          </h1>
          <p className="text-xl text-gray-600 dark:text-gray-300">
            Protect yourself from online scams, phishing, and fraud
          </p>
        </div>

        {/* Detection Form */}
        <div className="bg-white dark:bg-gray-800 rounded-2xl shadow-2xl p-8 mb-8">
          <h2 className="text-2xl font-bold text-gray-800 dark:text-white mb-6">
            Analyze Suspicious Content
          </h2>

          {/* Category Selection */}
          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">
              What are you checking?
            </label>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
              {[
                { value: "sms", label: "SMS/Text", icon: <FaEnvelope /> },
                { value: "url", label: "URL/Link", icon: <FaLink /> },
                { value: "phone", label: "Phone", icon: <FaPhone /> },
                { value: "general", label: "General", icon: <FaShieldAlt /> }
              ].map((cat) => (
                <button
                  key={cat.value}
                  onClick={() => setCategory(cat.value)}
                  className={`p-4 rounded-lg border-2 transition flex flex-col items-center space-y-2 ${
                    category === cat.value
                      ? "border-blue-600 bg-blue-50 dark:bg-blue-900/30 text-blue-600 dark:text-blue-400"
                      : "border-gray-300 dark:border-gray-600 hover:border-blue-400 text-gray-600 dark:text-gray-400"
                  }`}
                  data-testid={`category-${cat.value}`}
                >
                  <span className="text-2xl">{cat.icon}</span>
                  <span className="font-medium text-sm">{cat.label}</span>
                </button>
              ))}
            </div>
          </div>

          {/* Text Input */}
          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Enter content to analyze
            </label>
            <textarea
              value={text}
              onChange={(e) => setText(e.target.value)}
              placeholder={`Enter ${category === "url" ? "URL" : category === "phone" ? "phone number" : "message"} to check...`}
              className="w-full px-4 py-3 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-blue-500 focus:border-transparent transition"
              rows="4"
              data-testid="text-input"
            />
          </div>

          {/* Submit Button */}
          <button
            onClick={detectScam}
            disabled={loading}
            className="w-full py-4 px-6 rounded-lg bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white font-bold text-lg shadow-lg hover:shadow-xl transition disabled:opacity-50 disabled:cursor-not-allowed"
            data-testid="detect-button"
          >
            {loading ? "Analyzing..." : "🔍 Detect Scam"}
          </button>

          {/* Error Message */}
          {error && (
            <div className="mt-4 p-4 bg-red-100 dark:bg-red-900/30 border border-red-400 dark:border-red-700 rounded-lg" data-testid="error-message">
              <p className="text-red-700 dark:text-red-400">{error}</p>
            </div>
          )}
        </div>

        {/* Results */}
        {result && (
          <div 
            className={`rounded-2xl shadow-2xl p-8 ${
              result.is_scam 
                ? "bg-red-50 dark:bg-red-900/20 border-2 border-red-500" 
                : "bg-green-50 dark:bg-green-900/20 border-2 border-green-500"
            }`}
            data-testid="result-container"
          >
            <div className="flex items-center justify-between mb-6">
              <div className="flex items-center space-x-3">
                {result.is_scam ? (
                  <FaExclamationTriangle className="text-5xl text-red-600 dark:text-red-400" />
                ) : (
                  <FaCheckCircle className="text-5xl text-green-600 dark:text-green-400" />
                )}
                <div>
                  <h3 className={`text-3xl font-bold ${
                    result.is_scam ? "text-red-700 dark:text-red-400" : "text-green-700 dark:text-green-400"
                  }`} data-testid="result-prediction">
                    {result.prediction}
                  </h3>
                  <p className="text-gray-600 dark:text-gray-400">
                    Confidence: <span className="font-bold" data-testid="result-confidence">{(result.confidence * 100).toFixed(1)}%</span>
                  </p>
                </div>
              </div>
            </div>

            <p className="text-lg text-gray-700 dark:text-gray-300 mb-6" data-testid="result-explanation">
              {result.explanation}
            </p>

            {result.top_indicators && result.top_indicators.length > 0 && (
              <div>
                <h4 className="font-bold text-gray-800 dark:text-white mb-3">
                  🎯 Key Indicators:
                </h4>
                <div className="space-y-2">
                  {result.top_indicators.slice(0, 5).map((indicator, idx) => (
                    <div 
                      key={idx}
                      className="flex items-center justify-between bg-white dark:bg-gray-800 p-3 rounded-lg"
                    >
                      <span className="text-gray-700 dark:text-gray-300 font-medium">
                        "{indicator.feature}"
                      </span>
                      <span className="text-sm text-gray-500 dark:text-gray-400">
                        Score: {indicator.score.toFixed(3)}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

const Analytics = () => {
  const [analytics, setAnalytics] = useState(null);
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAnalytics();
  }, []);

  const fetchAnalytics = async () => {
    try {
      const [analyticsRes, logsRes] = await Promise.all([
        axios.get(`${API}/analytics`),
        axios.get(`${API}/logs?limit=10`)
      ]);
      setAnalytics(analyticsRes.data);
      setLogs(logsRes.data.logs || []);
    } catch (err) {
      console.error("Failed to fetch analytics:", err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 dark:bg-gray-900 flex items-center justify-center">
        <div className="text-2xl text-gray-600 dark:text-gray-400">Loading analytics...</div>
      </div>
    );
  }

  const pieData = [
    { name: "Scam", value: analytics?.scam_detected || 0 },
    { name: "Legit", value: analytics?.legit_detected || 0 }
  ];

  const categoryData = Object.entries(analytics?.categories || {}).map(([name, value]) => ({
    name: name.toUpperCase(),
    count: value
  }));

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 py-12 px-4">
      <div className="container mx-auto max-w-7xl">
        <div className="mb-12">
          <h1 className="text-4xl font-extrabold text-gray-900 dark:text-white mb-2" data-testid="analytics-title">
            📊 Analytics Dashboard
          </h1>
          <p className="text-gray-600 dark:text-gray-400">
            Real-time scam detection insights and statistics
          </p>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-12">
          <div className="bg-white dark:bg-gray-800 rounded-xl shadow-lg p-6">
            <div className="text-sm text-gray-500 dark:text-gray-400 mb-1">Total Scans</div>
            <div className="text-3xl font-bold text-gray-900 dark:text-white" data-testid="total-predictions">
              {analytics?.total_predictions || 0}
            </div>
          </div>

          <div className="bg-red-50 dark:bg-red-900/20 rounded-xl shadow-lg p-6 border-2 border-red-200 dark:border-red-800">
            <div className="text-sm text-red-600 dark:text-red-400 mb-1">Scams Detected</div>
            <div className="text-3xl font-bold text-red-700 dark:text-red-400" data-testid="scam-count">
              {analytics?.scam_detected || 0}
            </div>
          </div>

          <div className="bg-green-50 dark:bg-green-900/20 rounded-xl shadow-lg p-6 border-2 border-green-200 dark:border-green-800">
            <div className="text-sm text-green-600 dark:text-green-400 mb-1">Legit Content</div>
            <div className="text-3xl font-bold text-green-700 dark:text-green-400" data-testid="legit-count">
              {analytics?.legit_detected || 0}
            </div>
          </div>

          <div className="bg-blue-50 dark:bg-blue-900/20 rounded-xl shadow-lg p-6 border-2 border-blue-200 dark:border-blue-800">
            <div className="text-sm text-blue-600 dark:text-blue-400 mb-1">Avg Confidence</div>
            <div className="text-3xl font-bold text-blue-700 dark:text-blue-400">
              {((analytics?.avg_confidence || 0) * 100).toFixed(1)}%
            </div>
          </div>
        </div>

        {/* Charts */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mb-12">
          {/* Pie Chart */}
          <div className="bg-white dark:bg-gray-800 rounded-xl shadow-lg p-6">
            <h3 className="text-xl font-bold text-gray-800 dark:text-white mb-4">
              Detection Distribution
            </h3>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={(entry) => `${entry.name}: ${entry.value}`}
                  outerRadius={100}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {pieData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>

          {/* Bar Chart */}
          <div className="bg-white dark:bg-gray-800 rounded-xl shadow-lg p-6">
            <h3 className="text-xl font-bold text-gray-800 dark:text-white mb-4">
              Category Breakdown
            </h3>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={categoryData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="count" fill="#3B82F6" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Recent Logs */}
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-lg p-6">
          <h3 className="text-xl font-bold text-gray-800 dark:text-white mb-4">
            📜 Recent Detections
          </h3>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-gray-200 dark:border-gray-700">
                  <th className="text-left py-3 px-4 text-gray-600 dark:text-gray-400 font-semibold">Category</th>
                  <th className="text-left py-3 px-4 text-gray-600 dark:text-gray-400 font-semibold">Text</th>
                  <th className="text-left py-3 px-4 text-gray-600 dark:text-gray-400 font-semibold">Result</th>
                  <th className="text-left py-3 px-4 text-gray-600 dark:text-gray-400 font-semibold">Confidence</th>
                </tr>
              </thead>
              <tbody>
                {logs.map((log, idx) => (
                  <tr key={idx} className="border-b border-gray-100 dark:border-gray-700 hover:bg-gray-50 dark:hover:bg-gray-750">
                    <td className="py-3 px-4">
                      <span className="px-3 py-1 rounded-full text-xs font-medium bg-blue-100 dark:bg-blue-900 text-blue-800 dark:text-blue-200">
                        {log.category}
                      </span>
                    </td>
                    <td className="py-3 px-4 text-gray-700 dark:text-gray-300 max-w-md truncate">
                      {log.text}
                    </td>
                    <td className="py-3 px-4">
                      <span className={`px-3 py-1 rounded-full text-xs font-bold ${
                        log.is_scam 
                          ? "bg-red-100 dark:bg-red-900 text-red-800 dark:text-red-200" 
                          : "bg-green-100 dark:bg-green-900 text-green-800 dark:text-green-200"
                      }`}>
                        {log.is_scam ? "SCAM" : "LEGIT"}
                      </span>
                    </td>
                    <td className="py-3 px-4 text-gray-700 dark:text-gray-300 font-medium">
                      {(log.confidence * 100).toFixed(1)}%
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};

const Reports = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const response = await axios.get(`${API}/stats`);
      setStats(response.data);
    } catch (err) {
      console.error("Failed to fetch stats:", err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 dark:bg-gray-900 flex items-center justify-center">
        <div className="text-2xl text-gray-600 dark:text-gray-400">Loading reports...</div>
      </div>
    );
  }

  const india = stats?.india || {};
  const tn = stats?.tamil_nadu || {};

  const indiaData = [
    { year: "2023", cases: 344000 },
    { year: "2024", cases: india.total_cases || 0 }
  ];

  const cityData = Object.entries(india.major_cities || {}).map(([name, cases]) => ({
    name,
    cases
  })).slice(0, 6);

  const tnScamTypes = Object.entries(tn.scam_types || {}).map(([name, percentage]) => ({
    name: name.replace(/_/g, ' ').toUpperCase(),
    percentage
  }));

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 py-12 px-4">
      <div className="container mx-auto max-w-7xl">
        <div className="mb-12">
          <h1 className="text-4xl font-extrabold text-gray-900 dark:text-white mb-2" data-testid="reports-title">
            📊 Cybercrime Reports: India & Tamil Nadu
          </h1>
          <p className="text-gray-600 dark:text-gray-400">
            Comprehensive analysis based on NCRB data
          </p>
        </div>

        {/* India Stats */}
        <div className="bg-gradient-to-r from-blue-600 to-indigo-600 rounded-2xl shadow-2xl p-8 mb-8 text-white">
          <h2 className="text-3xl font-bold mb-6">🇮🇳 National Statistics (India)</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
            <div>
              <div className="text-sm opacity-90">Total Cases</div>
              <div className="text-3xl font-bold">{(india.total_cases || 0).toLocaleString()}</div>
            </div>
            <div>
              <div className="text-sm opacity-90">Financial Fraud</div>
              <div className="text-3xl font-bold">{(india.financial_fraud || 0).toLocaleString()}</div>
            </div>
            <div>
              <div className="text-sm opacity-90">Amount Lost</div>
              <div className="text-3xl font-bold">₹{india.amount_lost_crores} Cr</div>
            </div>
            <div>
              <div className="text-sm opacity-90">YoY Growth</div>
              <div className="text-3xl font-bold text-red-300">+{india.growth_rate_yoy}%</div>
            </div>
          </div>
        </div>

        {/* Charts Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mb-8">
          {/* India Trend */}
          <div className="bg-white dark:bg-gray-800 rounded-xl shadow-lg p-6">
            <h3 className="text-xl font-bold text-gray-800 dark:text-white mb-4">
              India Cybercrime Trend
            </h3>
            <ResponsiveContainer width="100%" height={250}>
              <LineChart data={indiaData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="year" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="cases" stroke="#EF4444" strokeWidth={3} />
              </LineChart>
            </ResponsiveContainer>
          </div>

          {/* Top Cities */}
          <div className="bg-white dark:bg-gray-800 rounded-xl shadow-lg p-6">
            <h3 className="text-xl font-bold text-gray-800 dark:text-white mb-4">
              Top Affected Cities
            </h3>
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={cityData} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis type="number" />
                <YAxis dataKey="name" type="category" width={80} />
                <Tooltip />
                <Bar dataKey="cases" fill="#3B82F6" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Tamil Nadu Section */}
        <div className="bg-gradient-to-r from-orange-500 to-red-600 rounded-2xl shadow-2xl p-8 mb-8 text-white">
          <h2 className="text-3xl font-bold mb-6">🏛️ Tamil Nadu Statistics</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
            <div>
              <div className="text-sm opacity-90">Total Cases</div>
              <div className="text-3xl font-bold">{(tn.total_cases || 0).toLocaleString()}</div>
            </div>
            <div>
              <div className="text-sm opacity-90">Financial Fraud</div>
              <div className="text-3xl font-bold">{(tn.financial_fraud || 0).toLocaleString()}</div>
            </div>
            <div>
              <div className="text-sm opacity-90">Amount Lost</div>
              <div className="text-3xl font-bold">₹{tn.amount_lost_crores} Cr</div>
            </div>
            <div>
              <div className="text-sm opacity-90">Cases Solved</div>
              <div className="text-3xl font-bold text-green-300">{tn.cases_solved_percent}%</div>
            </div>
          </div>
        </div>

        {/* TN Scam Types */}
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-lg p-6 mb-8">
          <h3 className="text-xl font-bold text-gray-800 dark:text-white mb-4">
            Common Scam Types in Tamil Nadu
          </h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={tnScamTypes}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" angle={-45} textAnchor="end" height={100} />
              <YAxis />
              <Tooltip />
              <Bar dataKey="percentage" fill="#F59E0B">
                {tnScamTypes.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Emergency Contacts */}
        <div className="bg-gradient-to-r from-red-600 to-pink-600 rounded-2xl shadow-2xl p-8 text-white">
          <h3 className="text-2xl font-bold mb-4">🚨 Emergency Contacts</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="bg-white/10 backdrop-blur-sm rounded-lg p-4">
              <div className="text-sm opacity-90 mb-1">National Helpline</div>
              <div className="text-3xl font-bold">1930</div>
            </div>
            <div className="bg-white/10 backdrop-blur-sm rounded-lg p-4">
              <div className="text-sm opacity-90 mb-1">Online Portal</div>
              <div className="text-lg font-bold">cybercrime.gov.in</div>
            </div>
            <div className="bg-white/10 backdrop-blur-sm rounded-lg p-4">
              <div className="text-sm opacity-90 mb-1">Email</div>
              <div className="text-lg font-bold truncate">complaints@cybercrime.gov.in</div>
            </div>
          </div>
        </div>

        {/* Download Report */}
        <div className="mt-8 text-center">
          <a 
            href={`${API}/report/pdf`}
            download
            className="inline-flex items-center space-x-2 px-8 py-4 bg-blue-600 hover:bg-blue-700 text-white font-bold rounded-lg shadow-lg transition"
            data-testid="download-report"
          >
            <FaFileAlt />
            <span>Download Full Report (PDF)</span>
          </a>
        </div>
      </div>
    </div>
  );
};

const Footer = () => {
  return (
    <footer className="bg-gray-800 dark:bg-gray-900 text-white py-8">
      <div className="container mx-auto px-6 text-center">
        <p className="text-gray-400">
          © 2024 ScamGuard AI - Protecting India from cyber threats
        </p>
        <p className="text-sm text-gray-500 mt-2">
          Built with FastAPI, React, and Machine Learning
        </p>
      </div>
    </footer>
  );
};

// ===== MAIN APP =====

function App() {
  const [theme, setTheme] = useState(() => {
    // System preference
    if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
      document.documentElement.classList.add('dark');
      return 'dark';
    }
    return 'light';
  });

  return (
    <div className="App">
      <BrowserRouter>
        <Navbar theme={theme} setTheme={setTheme} />
        <Routes>
          <Route path="/" element={<ScamDetector />} />
          <Route path="/analytics" element={<Analytics />} />
          <Route path="/reports" element={<Reports />} />
        </Routes>
        <Footer />
      </BrowserRouter>
    </div>
  );
}

export default App;
