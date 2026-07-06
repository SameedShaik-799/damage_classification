import React, { useState, useCallback } from 'react';
import axios from 'axios';
import { UploadCloud, AlertTriangle, ShieldCheck, Activity, Image as ImageIcon } from 'lucide-react';

function App() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [dragActive, setDragActive] = useState(false);

  const handleDrag = useCallback((e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  }, []);

  const handleDrop = useCallback((e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFile(e.dataTransfer.files[0]);
    }
  }, []);

  const handleChange = (e) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      handleFile(e.target.files[0]);
    }
  };

  const handleFile = (file) => {
    if (!file.type.startsWith('image/')) {
      setError('Please upload an image file (png, jpg, jpeg).');
      return;
    }
    setError(null);
    setSelectedFile(file);
    setPreviewUrl(URL.createObjectURL(file));
    setResult(null); // Reset previous results
  };

  const handleAnalyze = async () => {
    if (!selectedFile) return;

    setLoading(true);
    setError(null);

    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
      // In production, this would point to the deployed FastAPI backend URL
      const response = await axios.post('http://localhost:8000/predict', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      setResult(response.data);
    } catch (err) {
      console.error(err);
      setError(err.response?.data?.detail || 'Failed to analyze the image. Is the backend running?');
    } finally {
      setLoading(false);
    }
  };

  const getRiskColorClass = (riskLevel) => {
    if (riskLevel?.includes('High')) return 'danger';
    if (riskLevel?.includes('Medium')) return 'warning';
    return 'success';
  };

  return (
    <div className="container">
      <h1>AI Cyclone Damage Assessment</h1>
      <p className="subtitle">
        Upload post-cyclone satellite imagery for instant, AI-powered structural damage prediction. 
        Designed to assist SDG-13 Climate Action efforts.
      </p>

      <div className={result ? 'grid-2' : ''} style={!result ? { maxWidth: '700px', margin: '0 auto' } : {}}>
        
        {/* Upload Section */}
        <div className="glass-panel">
          <h2>Input Imagery</h2>
          
          <div 
            className={`upload-zone ${dragActive ? 'drag-active' : ''}`}
            onDragEnter={handleDrag}
            onDragLeave={handleDrag}
            onDragOver={handleDrag}
            onDrop={handleDrop}
          >
            <input type="file" accept="image/*" onChange={handleChange} />
            
            {previewUrl ? (
              <img src={previewUrl} alt="Preview" className="image-preview" />
            ) : (
              <>
                <UploadCloud className="upload-icon" />
                <h3>Drag & Drop Satellite Image Here</h3>
                <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', marginTop: '0.5rem' }}>
                  Supports JPG, PNG formats. High resolution recommended.
                </p>
              </>
            )}
          </div>

          <div style={{ marginTop: '1.5rem', textAlign: 'center' }}>
            <button 
              className="btn" 
              onClick={handleAnalyze} 
              disabled={!selectedFile || loading}
              style={{ width: '100%', justifyContent: 'center' }}
            >
              {loading ? (
                <>
                  <div className="loader"></div> Analyzing...
                </>
              ) : (
                <>
                  <Activity size={20} /> Analyze Damage
                </>
              )}
            </button>
            {error && <p style={{ color: 'var(--danger)', marginTop: '1rem' }}>{error}</p>}
          </div>
        </div>

        {/* Results Section */}
        {result && (
          <div className="glass-panel result-card">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
              <h2>Assessment Report</h2>
              <span className={`badge ${getRiskColorClass(result.risk_level)}`}>
                {result.risk_level}
              </span>
            </div>

            <div className="stat-row">
              <div>
                <span style={{ color: 'var(--text-muted)', fontSize: '0.9rem', textTransform: 'uppercase' }}>Primary Prediction</span>
                <div style={{ fontSize: '1.5rem', fontWeight: 'bold', marginTop: '0.2rem' }}>
                  {result.prediction}
                </div>
              </div>
              <div style={{ textAlign: 'right' }}>
                <span style={{ color: 'var(--text-muted)', fontSize: '0.9rem', textTransform: 'uppercase' }}>Confidence</span>
                <div style={{ fontSize: '1.5rem', fontWeight: 'bold', color: 'var(--accent)' }}>
                  {result.confidence}%
                </div>
              </div>
            </div>

            <div>
              <h3>Class Probabilities</h3>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', marginTop: '1rem' }}>
                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.9rem' }}>
                    <span>Destroyed</span>
                    <span>{result.probabilities.destroyed}%</span>
                  </div>
                  <div className="progress-container">
                    <div className="progress-bar" style={{ width: `${result.probabilities.destroyed}%`, background: 'var(--danger)' }}></div>
                  </div>
                </div>
                
                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.9rem' }}>
                    <span>Major Damage</span>
                    <span>{result.probabilities.major}%</span>
                  </div>
                  <div className="progress-container">
                    <div className="progress-bar" style={{ width: `${result.probabilities.major}%`, background: 'var(--warning)' }}></div>
                  </div>
                </div>

                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.9rem' }}>
                    <span>No / Minor Damage</span>
                    <span>{result.probabilities.no_minor}%</span>
                  </div>
                  <div className="progress-container">
                    <div className="progress-bar" style={{ width: `${result.probabilities.no_minor}%`, background: 'var(--success)' }}></div>
                  </div>
                </div>
              </div>
            </div>

            <div style={{ marginTop: 'auto', paddingTop: '1rem', borderTop: '1px solid var(--glass-border)' }}>
              <h3 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--text-main)' }}>
                <ShieldCheck size={20} color="var(--accent)" /> Recommended Action
              </h3>
              <p style={{ color: 'var(--text-muted)', lineHeight: '1.5', marginTop: '0.5rem' }}>
                {result.recommended_action}
              </p>
            </div>
          </div>
        )}

      </div>
    </div>
  );
}

export default App;
