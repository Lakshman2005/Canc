import React from 'react'
import { motion } from 'framer-motion'
import { Layers, Cpu, Search, Activity, Lock, Globe } from 'lucide-react'
import './Features.css'

const Features = () => {
  const features = [
    {
      icon: <Layers size={32} />,
      title: 'Multimodal Integration',
      desc: 'Seamlessly fuse WSI images and RNA-Seq data using Kronecker product tensors.'
    },
    {
      icon: <Cpu size={32} />,
      title: 'GCN-based Extraction',
      desc: 'Capturing spatial organization and community structure of cells within tumor microenvironments.'
    },
    {
      icon: <Search size={32} />,
      title: 'Salient Interpretation',
      desc: 'Localize salient features and interpret feature importance shifts across modalities.'
    },
    {
      icon: <Activity size={32} />,
      title: 'Survival Prediction',
      desc: 'Predict survival outcomes with higher accuracy than standard clinical grading.'
    },
    {
      icon: <Lock size={32} />,
      title: 'Secure Processing',
      desc: 'HIPAA-compliant data handling for sensitive genomic and pathology information.'
    },
    {
      icon: <Globe size={32} />,
      title: 'Cross-Cancer Validation',
      desc: 'Validated on multiple TCGA datasets including Glioma and Renal Carcinoma.'
    }
  ]

  return (
    <div className="features-page container section">
      <div className="section-header">
        <h1 className="gradient-text">Platform Features</h1>
        <p>A comprehensive toolkit for integrated cancer diagnosis and research.</p>
      </div>

      <div className="features-grid">
        {features.map((f, i) => (
          <motion.div 
            key={i}
            className="feature-card glass"
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ delay: i * 0.1 }}
          >
            <div className="f-icon">{f.icon}</div>
            <h3>{f.title}</h3>
            <p>{f.desc}</p>
          </motion.div>
        ))}
      </div>
    </div>
  )
}

export default Features
