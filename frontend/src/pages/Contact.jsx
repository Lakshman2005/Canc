import React from 'react'
import { Mail, Phone, MapPin, Send } from 'lucide-react'
import './Contact.css'

const Contact = () => {
  return (
    <div className="contact-page container section">
      <div className="section-header">
        <h1 className="gradient-text">Contact Our Team</h1>
        <p>Have questions about Pathomic Fusion? Reach out to our research and development team.</p>
      </div>

      <div className="contact-grid">
        <div className="contact-info">
          <div className="info-item">
            <Mail className="c-icon" />
            <div>
              <h3>Email</h3>
              <p>contact@pathomicfusion.ai</p>
            </div>
          </div>
          <div className="info-item">
            <Phone className="c-icon" />
            <div>
              <h3>Phone</h3>
              <p>+1 (555) 012-3456</p>
            </div>
          </div>
          <div className="info-item">
            <MapPin className="c-icon" />
            <div>
              <h3>Office</h3>
              <p>Biomedical AI Lab, Innovation Center<br />Cambridge, MA 02139</p>
            </div>
          </div>
        </div>

        <form className="contact-form glass">
          <div className="form-group">
            <label>Full Name</label>
            <input type="text" placeholder="John Doe" />
          </div>
          <div className="form-group">
            <label>Email Address</label>
            <input type="email" placeholder="john@example.com" />
          </div>
          <div className="form-group">
            <label>Message</label>
            <textarea placeholder="How can we help you?" rows="5"></textarea>
          </div>
          <button type="submit" className="btn btn-primary">
            Send Message <Send size={18} />
          </button>
        </form>
      </div>
    </div>
  )
}

export default Contact
