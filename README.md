# Advanced Pathomic Fusion: State-of-the-Art Cancer Diagnosis

This project is an advanced multimodal deep learning platform that integrates **Histopathology**, **Radiology**, and **Genomic** features using Transformer-based architectures for enhanced cancer diagnosis and prognosis.

## Major Novel Contributions
- **Vision Transformers (ViT)**: Utilizes ViT-Tiny encoders for both histology and radiology imaging streams, replacing traditional CNNs for better global context.
- **Radiology Branch**: A dedicated branch for macro-scale imaging features (CT/MRI), integrated into the triple-modality fusion pipeline.
- **Cross-Attention Fusion**: Implemented a Multi-head Co-Attention mechanism that allows modalities to dynamically attend to each other, capturing deep cross-modal dependencies.
- **Missing Modality Robustness (cGAN)**: A generative reconstruction branch that "imagines" features from missing modalities (e.g., when a radiology scan is unavailable) to maintain diagnostic confidence.
- **Clinical Explainability**: Real-time attention map logging that identifies which image regions and genomic markers most influenced the model's decision.

## Project Structure
- `frontend/`: React + Vite application (Advanced Clinical UI)
- `backend/`: FastAPI + PyTorch backend (ViT-Transformer Pipeline)
- `data/`: (Located inside `backend/data/`) Lung and Colon cancer image dataset.

## How to Run the Project

### Prerequisites
- Node.js (v18+)
- Python (3.11+)
- Pip

### 1. Setup Backend
Open a terminal in the `backend` directory:
```bash
# Install advanced dependencies
pip install fastapi uvicorn torch torchvision scikit-learn pillow pydantic
python main.py
```
The backend starts at `http://localhost:8000`.

### 2. Setup Frontend
Open a terminal in the `frontend` directory:
```bash
npm install
npm run dev
```
The frontend starts at `http://localhost:5173`.

## Advanced Features
- **Triple-Modality Analysis**: 4-step guided workflow (Histology → Radiology → Genomics → Review).
- **Diagnostic Insight Dashboard**: 
    - **Survival Probability**: Kaplan-Meier simulation based on fused features.
    - **Modality Contribution**: Radar charts showing the weight of Histology, Radiology, and Genomics.
    - **Auto-Recon Status**: Monitoring the cGAN reconstruction performance for missing data.
    - **Explainability Log**: Natural language interpretation of Transformer attention heads.

## Technology Stack
- **AI Models**: Vision Transformers (ViT), Multi-head Co-Attention, Generative Decoders (cGAN).
- **Backend**: FastAPI (Python), PyTorch, Torchvision.
- **Frontend**: React, Framer Motion, Chart.js, Lucide Icons.
- **Design**: Clinical Tech Aesthetic with Glassmorphism and Responsive Layouts.
