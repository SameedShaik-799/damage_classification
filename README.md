# 🌍 AI Cyclone Damage Assessment Web App

![Dashboard](screenshots/dashboard.png)

## 📌 Overview
The **AI Cyclone Damage Assessment** is a professional, full-stack web application designed to automatically assess structural damage from post-cyclone satellite imagery. Aligning with **SDG-13: Climate Action**, this tool provides rapid, AI-driven predictions to assist in disaster response, rescue prioritization, and infrastructure monitoring.

It features a robust **PyTorch** deep learning backend (TransResGRU-SE model) and a highly aesthetic, responsive **React** frontend with a modern glassmorphism UI.

## 🚀 Key Features
*   **Aesthetic & Professional UI**: Premium dark mode design with frosted glass panels, modern typography, and smooth micro-animations.
*   **Interactive Drag & Drop**: Seamless image uploading experience.
*   **Real-time AI Prediction**: Fast inference using a trained `TransResGRU-SE` model.
*   **Detailed Analytics**: Visualized confidence scores, class probabilities, risk levels, and recommended actions.
*   **Full-Stack Architecture**: Clean separation between a FastAPI backend and a Vite+React frontend.

## 📸 Screenshots

### Image Upload (Input)
![Input Imagery](screenshots/input.png)

### Assessment Report (Output)
![Output Prediction](screenshots/output.png)

## 🛠️ Technology Stack
*   **Machine Learning**: PyTorch, TorchVision
*   **Backend API**: FastAPI, Uvicorn, Python
*   **Frontend**: React.js, Vite, Axios, Lucide React (Icons)
*   **Styling**: Custom CSS (Glassmorphism, CSS Variables)

## ⚙️ Local Setup & Installation

### Prerequisites
*   Python 3.8+
*   Node.js (v16+)
*   npm or yarn

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/cyclone-damage-assessment.git
cd cyclone-damage-assessment
```

### 2. Backend Setup (FastAPI)
Navigate to the root directory and create a virtual environment (optional but recommended):
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Mac/Linux
source venv/bin/activate
```
Install the required Python packages:
```bash
pip install -r requirements.txt
```
*(Note: Ensure your trained model `best_transresgru_se.pt` is placed in the root directory)*

### 3. Frontend Setup (React + Vite)
Open a new terminal window, navigate to the `frontend` directory, and install dependencies:
```bash
cd frontend
npm install
```

## 🚀 Running the Application

### The Easy Way (Windows)
Simply double-click the **`start.bat`** file in the root directory. This will automatically start both the backend API and the frontend UI in separate terminal windows.

### The Manual Way
**Start the Backend:**
```bash
uvicorn api:app --reload --host 0.0.0.0 --port 8000
```
**Start the Frontend:**
```bash
cd frontend
npm run dev
```

*   The **Frontend UI** will be available at: `http://localhost:5173`
*   The **Backend API** will be available at: `http://localhost:8000`

## 🧠 Model Details
The AI uses a hybrid **TransResGRU-SE** architecture. It extracts features using an EfficientNetV2 backbone, enhances them with Squeeze-and-Excitation (SE) blocks, models sequential dependencies with a Bidirectional GRU, and refines them through a Transformer Encoder.

### Damage Classes:
1.  **No / Minor Damage** (Low Risk)
2.  **Major Damage** (Medium Risk)
3.  **Destroyed** (High Risk)
