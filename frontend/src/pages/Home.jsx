import React from 'react'
import { Link } from 'react-router-dom'
import { ArrowRight, Microscope, Dna, Brain, BarChart3 } from 'lucide-react'
import { motion } from 'framer-motion'
import './Home.css'

const Home = () => {
  return (
    <div className="home-page">
      <section className="hero section">
        <div className="container hero-grid">
          <motion.div 
            className="hero-text"
            initial={{ opacity: 0, x: -50 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.8 }}
          >
            <span className="badge">AI-Powered Oncology</span>
            <h1 className="hero-title">
              Fusing <span className="gradient-text">Histopathology</span> & <span className="gradient-text">Genomics</span>
            </h1>
            <p className="hero-description">
              Pathomic Fusion is an integrated framework for cancer diagnosis and prognosis. 
              Leveraging multimodal deep learning to bridge the gap between cellular morphology and molecular profiles.
            </p>
            <div className="hero-btns">
              <Link to="/analysis" className="btn btn-primary">
                Start Analysis <ArrowRight size={20} />
              </Link>
              <Link to="/about" className="btn btn-outline">Learn More</Link>
            </div>
          </motion.div>
          
          <motion.div 
            className="hero-visual"
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 1, delay: 0.2 }}
          >
            <div className="visual-container glass">
              <div className="floating-icons">
                <Microscope className="icon microscope" />
                <Dna className="icon dna" />
                <Brain className="icon brain" />
              </div>
              <div className="main-illustration">
                {/* Simulated AI Fusion Visual */}
                <div className="fusion-core"></div>
                <div className="pulse-ring"></div>
                <div className="pulse-ring delay-1"></div>
                <div className="pulse-ring delay-2"></div>
              </div>
            </div>
          </motion.div>
        </div>
      </section>

      <section className="quick-stats container">
        <div className="stat-card glass">
          <Brain className="stat-icon" />
          <h3>Deep Learning</h3>
          <p>End-to-end multimodal architecture</p>
        </div>
        <div className="stat-card glass">
          <Dna className="stat-icon" />
          <h3>Genomic Integration</h3>
          <p>RNA-Seq and Mutation profile fusion</p>
        </div>
        <div className="stat-card glass">
          <Microscope className="stat-icon" />
          <h3>Histology Analysis</h3>
          <p>WSI feature extraction with GCNs</p>
        </div>
        <div className="stat-card glass">
          <BarChart3 className="stat-icon" />
          <h3>Prognostic Power</h3>
          <p>High accuracy survival predictions</p>
        </div>
      </section>
    </div>
  )
}

export default Home
