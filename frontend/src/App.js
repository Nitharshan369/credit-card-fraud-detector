import React, { useState, useEffect } from 'react';
import axios from 'axios';
import {
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  LineChart,
  Line
} from 'recharts';
import Papa from 'papaparse';
import './index.css';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

function App() {
  const [formData, setFormData] = useState({});
  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [transactions, setTransactions] = useState([]);
  const [showTransactions, setShowTransactions] = useState(false);

  // Initialize form with default values
  useEffect(() => {
    const defaultValues = {};
    for (let i = 1; i <= 28; i++) {
      defaultValues[`V${i}`] = '';
    }
    defaultValues['Time'] = '';
    defaultValues['Amount'] = '';
    setFormData(defaultValues);
  }, []);

  // Fetch analytics on component mount and periodically
  useEffect(() => {
    fetchAnalytics();
    fetchTransactions();
    const interval = setInterval(() => {
      fetchAnalytics();
      fetchTransactions();
    }, 30000); // Refresh every 30 seconds
    return () => clearInterval(interval);
  }, []);

  const fetchAnalytics = async () => {
    try {
      const response = await axios.get(`${API_URL}/analytics`);
      setAnalytics(response.data);
    } catch (err) {
      console.error('Error fetching analytics:', err);
    }
  };

  const fetchTransactions = async () => {
    try {
      const response = await axios.get(`${API_URL}/transactions`);
      setTransactions(response.data.transactions || []);
    } catch (err) {
      console.error('Error fetching transactions:', err);
    }
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData({
      ...formData,
      [name]: value === '' ? '' : parseFloat(value) || 0
    });
  };

  const handlePredict = async () => {
    setLoading(true);
    setError(null);
    setPrediction(null);

    try {
      // Validate all fields are filled
      const allFilled = Object.values(formData).every(val => val !== '');
      if (!allFilled) {
        throw new Error('Please fill in all fields');
      }

      const response = await axios.post(`${API_URL}/predict`, formData);
      setPrediction(response.data);
      fetchAnalytics();
      fetchTransactions();
    } catch (err) {
      setError(err.response?.data?.error || err.message || 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = (e) => {
    const file = e.target.files[0];
    if (!file) return;

    Papa.parse(file, {
      header: true,
      complete: async (results) => {
        try {
          setLoading(true);
          setError(null);

          // Filter out rows with Class column (if present)
          const transactions = results.data
            .filter(row => row.Class === undefined || row.Class === '')
            .map(row => {
              const transaction = {};
              Object.keys(row).forEach(key => {
                if (key !== 'Class') {
                  transaction[key] = parseFloat(row[key]) || 0;
                }
              });
              return transaction;
            });

          if (transactions.length === 0) {
            throw new Error('No valid transactions found in CSV');
          }

          const response = await axios.post(`${API_URL}/predict/batch`, {
            transactions: transactions
          });

          setPrediction({
            batch: true,
            total_processed: response.data.total_processed,
            results: response.data.results
          });

          fetchAnalytics();
          fetchTransactions();
        } catch (err) {
          setError(err.response?.data?.error || err.message || 'An error occurred');
        } finally {
          setLoading(false);
        }
      },
      error: (error) => {
        setError('Error parsing CSV file: ' + error.message);
        setLoading(false);
      }
    });
  };

  const generateRandomSample = () => {
    // Generate random values within reasonable ranges
    const randomData = {};
    for (let i = 1; i <= 28; i++) {
      randomData[`V${i}`] = (Math.random() * 4 - 2).toFixed(4);
    }
    randomData['Time'] = Math.floor(Math.random() * 172792).toString();
    randomData['Amount'] = (Math.random() * 10000).toFixed(2);
    setFormData(randomData);
  };

  const chartData = analytics ? [
    { name: 'Non-Fraud', value: analytics.non_fraud_count, color: '#28a745' },
    { name: 'Fraud', value: analytics.fraud_count, color: '#dc3545' }
  ] : [];

  const recentTransactions = transactions.slice(0, 10);

  return (
    <div className="container">
      <div className="header">
        <h1>🔒 Credit Card Fraud Detection System</h1>
        <p>Real-time fraud detection powered by Machine Learning</p>
      </div>

      {/* Analytics Dashboard */}
      {analytics && (
        <div className="card" style={{ marginBottom: '20px' }}>
          <h2>📊 Analytics Dashboard</h2>
          <div className="stats-grid">
            <div className="stat-card">
              <h3>{analytics.total_transactions}</h3>
              <p>Total Transactions</p>
            </div>
            <div className="stat-card">
              <h3>{analytics.fraud_count}</h3>
              <p>Fraud Cases</p>
            </div>
            <div className="stat-card">
              <h3>{analytics.non_fraud_count}</h3>
              <p>Non-Fraud Cases</p>
            </div>
            <div className="stat-card">
              <h3>{analytics.fraud_rate.toFixed(2)}%</h3>
              <p>Fraud Rate</p>
            </div>
          </div>

          {analytics.total_transactions > 0 && (
            <div className="chart-container">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={chartData}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ percent }) => `${(percent * 100).toFixed(1)}%`}
                    outerRadius={140}
                    innerRadius={60}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {chartData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip 
                    contentStyle={{
                      backgroundColor: 'rgba(15, 23, 42, 0.9)',
                      border: '1px solid rgba(139, 92, 246, 0.4)',
                      borderRadius: '8px',
                      color: '#f1f5f9'
                    }}
                  />
                  <Legend 
                    wrapperStyle={{ color: '#cbd5e1', fontSize: '14px' }}
                    iconType="circle"
                  />
                </PieChart>
              </ResponsiveContainer>
              <div style={{
                position: 'absolute',
                top: '50%',
                left: '50%',
                transform: 'translate(-50%, -50%)',
                textAlign: 'center',
                zIndex: 2,
                pointerEvents: 'none'
              }}>
                <div style={{
                  fontSize: '2rem',
                  fontWeight: 800,
                  color: '#8b5cf6',
                  textShadow: '0 0 20px rgba(139, 92, 246, 0.5)',
                  fontFamily: 'Poppins, sans-serif'
                }}>
                  {analytics.fraud_rate.toFixed(1)}%
                </div>
                <div style={{
                  fontSize: '0.85rem',
                  color: '#94a3b8',
                  textTransform: 'uppercase',
                  letterSpacing: '0.1em',
                  marginTop: '4px'
                }}>
                  Fraud Rate
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      <div className="dashboard">
        {/* Prediction Form */}
        <div className="card">
          <h2>🔍 Fraud Detection</h2>
          
          <div className="file-upload" onClick={() => document.getElementById('file-input').click()}>
            <input
              id="file-input"
              type="file"
              accept=".csv"
              onChange={handleFileUpload}
            />
            <p>📁 Upload CSV file for batch prediction</p>
          </div>

          <div style={{ marginTop: '20px', marginBottom: '20px' }}>
            <button className="btn btn-secondary" onClick={generateRandomSample}>
              🎲 Generate Random Sample
            </button>
          </div>

          <div style={{ maxHeight: '400px', overflowY: 'auto', marginBottom: '15px' }}>
            {Object.keys(formData).map((key) => (
              <div key={key} className="form-group">
                <label>{key}</label>
                <input
                  type="number"
                  name={key}
                  value={formData[key]}
                  onChange={handleInputChange}
                  step="any"
                  placeholder={`Enter ${key}`}
                />
              </div>
            ))}
          </div>

          <div className="button-group">
            <button
              className="btn btn-primary"
              onClick={handlePredict}
              disabled={loading}
            >
              {loading ? '⏳ Predicting...' : '🚀 Predict Fraud'}
            </button>
            <button
              className="btn btn-secondary"
              onClick={() => {
                setPrediction(null);
                setError(null);
                const defaultValues = {};
                for (let i = 1; i <= 28; i++) {
                  defaultValues[`V${i}`] = '';
                }
                defaultValues['Time'] = '';
                defaultValues['Amount'] = '';
                setFormData(defaultValues);
              }}
            >
              🔄 Clear
            </button>
          </div>

          {error && <div className="error">❌ {error}</div>}

          {loading && <div className="loading">⏳ Processing...</div>}

          {prediction && !prediction.batch && (
            <div className={`result ${prediction.is_fraud ? 'fraud' : 'non-fraud'}`}>
              <h3>
                {prediction.is_fraud ? '🚨 FRAUD DETECTED' : '✅ LEGITIMATE TRANSACTION'}
              </h3>
              <p><strong>Transaction ID:</strong> {prediction.transaction_id}</p>
              <p><strong>Fraud Probability:</strong> {(prediction.fraud_probability * 100).toFixed(2)}%</p>
              <p><strong>Non-Fraud Probability:</strong> {(prediction.non_fraud_probability * 100).toFixed(2)}%</p>
              <div className="probability-bar">
                <div
                  className="probability-fill"
                  style={{ width: `${prediction.fraud_probability * 100}%` }}
                >
                  {(prediction.fraud_probability * 100).toFixed(1)}%
                </div>
              </div>
            </div>
          )}

          {prediction && prediction.batch && (
            <div className="result non-fraud">
              <h3>📊 Batch Prediction Complete</h3>
              <p><strong>Total Processed:</strong> {prediction.total_processed}</p>
              <p><strong>Fraud Detected:</strong> {prediction.results.filter(r => r.is_fraud).length}</p>
              <p><strong>Legitimate:</strong> {prediction.results.filter(r => !r.is_fraud).length}</p>
            </div>
          )}
        </div>

        {/* Recent Transactions */}
        <div className="card">
          <h2>📋 Recent Transactions</h2>
          <button
            className="btn btn-success"
            onClick={() => setShowTransactions(!showTransactions)}
            style={{ marginBottom: '15px' }}
          >
            {showTransactions ? 'Hide' : 'Show'} All Transactions
          </button>

          {showTransactions && transactions.length > 0 && (
            <div style={{ maxHeight: '500px', overflowY: 'auto' }}>
              <table className="transactions-table">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Prediction</th>
                    <th>Probability</th>
                    <th>Time</th>
                  </tr>
                </thead>
                <tbody>
                  {transactions.map((tx) => (
                    <tr key={tx.id}>
                      <td>{tx.id}</td>
                      <td>
                        <span className={`badge ${tx.prediction === 1 ? 'fraud' : 'non-fraud'}`}>
                          {tx.prediction === 1 ? 'Fraud' : 'Non-Fraud'}
                        </span>
                      </td>
                      <td>{(tx.probability * 100).toFixed(2)}%</td>
                      <td>{new Date(tx.timestamp).toLocaleString()}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {!showTransactions && recentTransactions.length > 0 && (
            <div>
              <table className="transactions-table">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Prediction</th>
                    <th>Probability</th>
                    <th>Time</th>
                  </tr>
                </thead>
                <tbody>
                  {recentTransactions.map((tx) => (
                    <tr key={tx.id}>
                      <td>{tx.id}</td>
                      <td>
                        <span className={`badge ${tx.prediction === 1 ? 'fraud' : 'non-fraud'}`}>
                          {tx.prediction === 1 ? 'Fraud' : 'Non-Fraud'}
                        </span>
                      </td>
                      <td>{(tx.probability * 100).toFixed(2)}%</td>
                      <td>{new Date(tx.timestamp).toLocaleString()}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {transactions.length === 0 && (
            <p style={{ textAlign: 'center', color: '#666', marginTop: '20px' }}>
              No transactions yet. Make a prediction to see results here.
            </p>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;
