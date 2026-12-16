# Pathomic Fusion Execution Procedure

This document provides a clear, step-by-step guide to setting up, running, and utilizing the Pathomic Fusion diagnostic platform. The project consists of a FastAPI Python backend (which runs the ViT and cGAN models) and a React frontend.

---

## 1. Prerequisites

Before starting, ensure you have the following installed on your machine:
- **Python 3.8+** (for the backend machine learning models)
- **Node.js 16+** (for the React frontend)
- **Git** (optional, for version control)

---

## 2. Backend Setup & Execution (FastAPI + PyTorch)

The backend handles all heavy lifting, including the Vision Transformers, the Cross-Attention Fusion mechanism, the Conditional GANs (cGAN) for synthetic data generation, and calculating all advanced metrics (F1-score, AUC, etc.).

### Step 2.1: Open a Terminal
Open a command prompt or PowerShell window and navigate to the backend directory:
```bash
cd "c:\Users\LAKSHMAN\Downloads\LMA\LMA Pro\Canc\backend"
```

### Step 2.2: Install Dependencies
Install the required Python packages (such as PyTorch, FastAPI, Uvicorn, Scikit-learn, etc.). If you have a `requirements.txt`, run:
```bash
pip install -r requirements.txt
```
*(If no requirements file is present, you will need at minimum: `torch torchvision fastapi uvicorn pydantic scikit-learn python-multipart Pillow`)*

### Step 2.3: Run the Backend Server
Start the FastAPI application using Python directly (or via Uvicorn):
```bash
python main.py
```
*Alternatively, you can run:* `uvicorn main:app --reload --host 0.0.0.0 --port 8000`

You should see output indicating the server is running on `http://0.0.0.0:8000`. Leave this terminal open.

---

## 3. Frontend Setup & Execution (React)

The frontend provides the interactive user interface, data upload portals, and the dynamic dashboard for displaying evaluation metrics.

### Step 3.1: Open a New Terminal
Open a **new** command prompt or PowerShell window (do not close the backend one) and navigate to the frontend directory:
```bash
cd "c:\Users\LAKSHMAN\Downloads\LMA\LMA Pro\Canc\frontend"
```

### Step 3.2: Install Dependencies
Install the necessary node modules for the React application:
```bash
npm install
```

### Step 3.3: Run the Frontend Server
Start the React development server:
```bash
npm run dev
```
*(Or `npm start` depending on whether the project uses Vite or Create React App).*

The frontend should now be accessible in your web browser, typically at `http://localhost:5173` or `http://localhost:3000`.

---

## 4. How to Use the Application

Once both servers are actively running, follow this procedure to utilize the platform:

1. **Access the Application**: Open your web browser and go to the local URL provided by the frontend terminal.
2. **Navigate to Analysis**: Go to the `/analysis` page to begin a new diagnostic session.
3. **Upload Modalities**:
   - **Histology (Step 1)**: Upload a sample H&E pathology image.
   - **Radiology (Step 2)**: You can upload a scan, or explicitly *skip* this step to test the **cGAN generative reconstruction** (the model will automatically synthesize the missing radiology features).
   - **Genomics (Step 3)**: Upload a genomic profile (CSV/JSON), which utilizes the **GenomicCGANGenerator** to align with the data.
4. **Run Fusion Analysis**: Click "Run Advanced Fusion". A loading screen will appear showing real-time training progress. You will see the new metrics (F1-score, AUC, Sensitivity, and cGAN Loss) update dynamically here.
5. **Review Dashboard**: Once processing is complete, you will be redirected to the `/dashboard`. Here you can view the final diagnostic predictions, the advanced evaluation metrics grid (Sensitivity, Specificity, AUC, F1), and the cross-attention clinical insights.

---

## 5. Troubleshooting
- **Port Conflicts**: If port 8000 is in use, modify the port in `backend/main.py` and update the `API_BASE_URL` in `frontend/src/api/config.js` to match.
- **CUDA Out of Memory**: If your GPU runs out of memory during the ViT processing, try reducing the `batch_size` in the `TrainingConfig` located inside `backend/main.py`.
