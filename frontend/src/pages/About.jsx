import React from 'react'
import { motion } from 'framer-motion'
import { Target, Users, ShieldCheck } from 'lucide-react'
import './About.css'

const About = () => {
  return (
    <div className="about-page container section">
      <motion.div 
        className="about-header"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <h1 className="gradient-text">About Pathomic Fusion</h1>
        <p className="large-text">Bridging the gap between morphology and molecular signatures for precision medicine.</p>
      </motion.div>

      <div className="about-grid">
        <div className="about-content">
          <h2>The Problem</h2>
          <p>Traditional cancer diagnosis often relies on either histopathology (looking at cell structures under a microscope) or genomics (analyzing DNA/RNA). While both are powerful, they capture different biological dimensions. Relying on one can lead to incomplete prognostic determinations.</p>
          
          <h2>Our Mission</h2>
          <p>Pathomic Fusion was developed to create a holistic view of the patient's tumor microenvironment. By integrating these heterogeneous data sources using advanced deep learning, we provide a more accurate and interpretable model for survival prediction and therapeutic response.</p>
        </div>
        
        <div className="about-stats glass">
          <div className="stat">
            <span className="stat-num">95%</span>
            <span className="stat-label">Fusion Accuracy</span>
          </div>
          <div className="stat">
            <span className="stat-num">10k+</span>
            <span className="stat-label">Samples Trained</span>
          </div>
          <div className="stat">
            <span className="stat-num">4+</span>
            <span className="stat-label">Cancer Types</span>
          </div>
        </div>
      </div>

      <div className="values-section">
        <div className="value-card glass">
          <Target className="value-icon" />
          <h3>Precision</h3>
          <p>High-resolution feature extraction from Whole Slide Images (WSI) and RNA-Seq data.</p>
        </div>
        <div className="value-card glass">
          <Users className="value-icon" />
          <h3>Patient-Centric</h3>
          <p>Designed to assist clinicians in making data-driven decisions for personalized care.</p>
        </div>
        <div className="value-card glass">
          <ShieldCheck className="value-icon" />
          <h3>Interpretable</h3>
          <p>Explainable AI results through attention maps and modality weighting.</p>
        </div>
      </div>
    </div>
  )
}

export default About
