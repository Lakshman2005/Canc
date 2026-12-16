import React from 'react'
import { Link } from 'react-router-dom'
import { Activity, Github, Twitter, Linkedin } from 'lucide-react'
import './Footer.css'

const Footer = () => {
  return (
    <footer className="footer section">
      <div className="container footer-grid">
        <div className="footer-brand">
          <Link to="/" className="logo">
            <Activity className="logo-icon" />
            <span>Pathomic<span>Fusion</span></span>
          </Link>
          <p>Advancing oncology through multimodal deep learning and data fusion.</p>
          <div className="social-links">
            <a href="#"><Github size={20} /></a>
            <a href="#"><Twitter size={20} /></a>
            <a href="#"><Linkedin size={20} /></a>
          </div>
        </div>

        <div className="footer-links">
          <h3>Platform</h3>
          <Link to="/">Home</Link>
          <Link to="/about">About</Link>
          <Link to="/features">Features</Link>
          <Link to="/analysis">Analyze</Link>
        </div>

        <div className="footer-links">
          <h3>Resources</h3>
          <a href="#">Documentation</a>
          <a href="#">Research Paper</a>
          <a href="#">API Reference</a>
          <a href="#">GitHub</a>
        </div>

        <div className="footer-links">
          <h3>Legal</h3>
          <a href="#">Privacy Policy</a>
          <a href="#">Terms of Service</a>
          <a href="#">HIPAA Compliance</a>
        </div>
      </div>
      <div className="footer-bottom container">
        <p>&copy; 2024 Pathomic Fusion. All rights reserved.</p>
      </div>
    </footer>
  )
}

export default Footer
