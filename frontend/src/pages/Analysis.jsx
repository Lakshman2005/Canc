import React, { useState, useEffect } from 'react'
import { Upload, FileText, Image as ImageIcon, Zap, CheckCircle2, Loader2, Database, Info, Activity } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { API_BASE_URL } from '../api/config'
import './Analysis.css'

const Analysis = () => {
  const [step, setStep] = useState(1)
  const [isProcessing, setIsProcessing] = useState(false)
  const [trainingStatus, setTrainingStatus] = useState(null)
  const [datasetInfo, setDatasetInfo] = useState(null)
  const [files, setFiles] = useState({ histology: null, radiology: null, genomic: null })
  const navigate = useNavigate()

  useEffect(() => {
    fetch(`${API_BASE_URL}/dataset-info`)
      .then(res => res.json())
      .then(data => setDatasetInfo(data))
      .catch(err => console.error("Failed to fetch dataset info", err))

    const interval = setInterval(() => {
      fetch(`${API_BASE_URL}/status`)
        .then(res => res.json())
        .then(data => {
          setTrainingStatus(data)
          if (data.is_training) {
            setIsProcessing(true)
          } else if (isProcessing && !data.is_training) {
            // Training finished! Let's run explainability on the uploaded files
            setIsProcessing(true);
            
            const formData = new FormData();
            formData.append("hist_file", files.histology);
            if (files.radiology) {
              formData.append("rad_file", files.radiology);
            }
            if (files.genomic) {
              formData.append("genomic_file", files.genomic);
            }
            
            fetch(`${API_BASE_URL}/explain`, {
              method: 'POST',
              body: formData
            })
            .then(res => res.json())
            .then(explainData => {
              localStorage.setItem("explain_results", JSON.stringify(explainData));
              clearInterval(interval);
              setIsProcessing(false);
              navigate('/dashboard');
            })
            .catch(err => {
              console.error("Clinical explanation failed", err);
              clearInterval(interval);
              setIsProcessing(false);
              navigate('/dashboard');
            });
          }
        })
    }, 1000)

    return () => clearInterval(interval)
  }, [isProcessing, navigate])

  const handleFileUpload = (type, e) => {
    const file = e.target.files[0]
    if (file) {
      setFiles(prev => ({ ...prev, [type]: file }))
    }
  }

  const startAnalysis = () => {
    setIsProcessing(true)
    fetch(`${API_BASE_URL}/train`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ epochs: 3, batch_size: 4, subset_size: 50 })
    })
    .catch(err => {
      console.error("Failed to start training", err)
      setIsProcessing(false)
    })
  }

  return (
    <div className="analysis-page container section">
      <div className="section-header">
        <h1 className="gradient-text">Advanced Pathomic Fusion</h1>
        <p>Triple-modality integration: Histopathology, Radiology, and Genomics with Transformer-based Co-Attention.</p>
      </div>

      <div className="analysis-steps">
        <div className={`step-indicator ${step >= 1 ? 'active' : ''}`}>1. Histology</div>
        <div className="step-line"></div>
        <div className={`step-indicator ${step >= 2 ? 'active' : ''}`}>2. Radiology</div>
        <div className="step-line"></div>
        <div className={`step-indicator ${step >= 3 ? 'active' : ''}`}>3. Genomics</div>
        <div className="step-line"></div>
        <div className={`step-indicator ${step >= 4 ? 'active' : ''}`}>4. Review</div>
      </div>

      <div className="upload-container">
        <AnimatePresence mode="wait">
          {step === 1 && (
            <motion.div 
              key="step1"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              className="upload-card glass"
            >
              <div className="icon-wrapper histology">
                <ImageIcon size={40} />
              </div>
              <h2>Histopathology (WSI)</h2>
              <p>Upload H&E stained whole slide image (SVS, TIFF, PNG)</p>
              <label className="file-input-label">
                <input type="file" onChange={(e) => handleFileUpload('histology', e)} accept="image/*" />
                <Upload size={20} /> {files.histology ? files.histology.name : 'Choose File'}
              </label>
              <button 
                className="btn btn-primary" 
                disabled={!files.histology}
                onClick={() => setStep(2)}
              >
                Next Step
              </button>
            </motion.div>
          )}

          {step === 2 && (
            <motion.div 
              key="step2"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              className="upload-card glass"
            >
              <div className="icon-wrapper radiology">
                <Activity size={40} />
              </div>
              <h2>Radiology (CT/MRI)</h2>
              <p>Upload macro-scale imaging features or DICOM-derived slices</p>
              <label className="file-input-label">
                <input type="file" onChange={(e) => handleFileUpload('radiology', e)} accept="image/*" />
                <Upload size={20} /> {files.radiology ? files.radiology.name : 'Choose File (Optional)'}
              </label>
              <p className="hint-text">If missing, the model will use Generative Reconstruction (cGAN) to estimate features.</p>
              <div className="btn-group">
                <button className="btn btn-outline" onClick={() => setStep(1)}>Back</button>
                <button 
                  className="btn btn-primary" 
                  onClick={() => setStep(3)}
                >
                  {files.radiology ? 'Next Step' : 'Skip (Use Reconstructor)'}
                </button>
              </div>
            </motion.div>
          )}

          {step === 3 && (
            <motion.div 
              key="step3"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              className="upload-card glass"
            >
              <div className="icon-wrapper genomic">
                <FileText size={40} />
              </div>
              <h2>Genomic Profile</h2>
              <p>Upload molecular features (RNA-Seq, CNV, Mutations in CSV/JSON)</p>
              <label className="file-input-label">
                <input type="file" onChange={(e) => handleFileUpload('genomic', e)} accept=".csv,.json" />
                <Upload size={20} /> {files.genomic ? files.genomic.name : 'Choose File'}
              </label>
              <div className="btn-group">
                <button className="btn btn-outline" onClick={() => setStep(2)}>Back</button>
                <button 
                  className="btn btn-primary" 
                  disabled={!files.genomic}
                  onClick={() => setStep(4)}
                >
                  Review
                </button>
              </div>
            </motion.div>
          )}

          {step === 4 && (
            <motion.div 
              key="step4"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              className="upload-card glass review-card"
            >
              <Zap size={40} className="review-icon" />
              <h2>Advanced Fusion Ready</h2>
              <div className="review-list">
                <div className="review-item">
                  <CheckCircle2 size={20} color="var(--secondary)" />
                  <span>Histology: {files.histology?.name}</span>
                </div>
                <div className="review-item">
                  <CheckCircle2 size={20} color={files.radiology ? "var(--secondary)" : "var(--accent)"} />
                  <span>Radiology: {files.radiology ? files.radiology.name : 'Missing (Reconstructing...)'}</span>
                </div>
                <div className="review-item">
                  <CheckCircle2 size={20} color="var(--secondary)" />
                  <span>Genomics: {files.genomic?.name}</span>
                </div>
              </div>
              <button 
                className="btn btn-primary btn-large" 
                onClick={startAnalysis}
                disabled={isProcessing}
              >
                {isProcessing ? (
                  <><Loader2 className="spinner" /> ViT-Attention Fusion...</>
                ) : (
                  'Run Advanced Fusion'
                )}
              </button>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {isProcessing && (
        <div className="processing-overlay">
          <div className="dna-spinner">
            <div className="base pair-1"></div>
            <div className="base pair-2"></div>
            <div className="base pair-3"></div>
          </div>
          <h3>ViT-Transformer Training in Progress...</h3>
          <div className="training-progress-bar">
            <div className="progress-fill" style={{ width: `${trainingStatus?.progress || 0}%` }}></div>
          </div>
          <div className="stats-grid">
            <div className="stat-item">
              <span className="label">Epoch</span>
              <span className="value">{trainingStatus?.current_epoch} / {trainingStatus?.total_epochs}</span>
            </div>
            <div className="stat-item">
              <span className="label">Clf Loss</span>
              <span className="value">{trainingStatus?.loss?.toFixed(4)}</span>
            </div>
            <div className="stat-item">
              <span className="label">Genomic G Loss</span>
              <span className="value">{trainingStatus?.g_loss?.toFixed(4)}</span>
            </div>
            <div className="stat-item">
              <span className="label">Genomic D Loss</span>
              <span className="value">{trainingStatus?.d_loss?.toFixed(4)}</span>
            </div>
            <div className="stat-item">
              <span className="label">Accuracy</span>
              <span className="value">{(trainingStatus?.accuracy * 100)?.toFixed(1)}%</span>
            </div>
            <div className="stat-item">
              <span className="label">F1-Score</span>
              <span className="value">{(trainingStatus?.f1_score * 100)?.toFixed(1)}%</span>
            </div>
            <div className="stat-item">
              <span className="label">AUC</span>
              <span className="value">{trainingStatus?.auc?.toFixed(3)}</span>
            </div>
            <div className="stat-item">
              <span className="label">Sensitivity</span>
              <span className="value">{(trainingStatus?.sensitivity * 100)?.toFixed(1)}%</span>
            </div>
          </div>
          <p className="sub-msg">Learning cross-modal dependencies via Multi-head Co-Attention</p>
        </div>
      )}

      {datasetInfo && (
        <section className="dataset-explorer glass">
          <div className="explorer-header">
            <Database size={24} />
            <h2>Dataset Overview</h2>
          </div>
          <div className="dataset-grid">
            {Object.entries(datasetInfo).map(([cat, count]) => (
              <div key={cat} className="dataset-item">
                <span className="cat-name">{cat.replace('_', ' ').toUpperCase()}</span>
                <span className="cat-count">{count} Samples</span>
              </div>
            ))}
          </div>
          <div className="explorer-info">
            <Info size={16} />
            <p>Training will use ViT-Tiny encoders for pathology and radiology imaging streams.</p>
          </div>
        </section>
      )}
    </div>
  )
}

export default Analysis
