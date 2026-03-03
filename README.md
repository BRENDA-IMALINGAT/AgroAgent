# AgroAgent Uganda: Autonomous Agri-Blockchain Ecosystem

AgroAgent Uganda is a premium AI-driven platform designed to empower Ugandan farmers with real-time agricultural intelligence, market negotiation, and blockchain-based reputation management.

## 🚀 Getting Started

Follow these steps to set up and run the project locally.

### 1. Prerequisites
- **Python 3.9+**
- **pip** (Python package manager)

### 2. Environment Setup
Create a virtual environment and install the required dependencies:

```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\activate

# Install dependencies
pip install -r backend/requirements.txt
```

### 3. Configuration
The system requires an environment file for API keys and blockchain settings.

1.  Navigate to the `backend` directory.
2.  Copy `.env.example` to `.env`:
    ```powershell
    cp .env.example .env
    ```
3.  Open `.env` and fill in your API keys:
    - `OPENAI_API_KEY`: For neural reasoning and NLP.
    - `SENTINEL_HUB_API_KEY`: For satellite imagery analysis.
    - `RPC_URL`: For blockchain interactions (Sepolia Testnet).

### 4. Database Setup
The project uses SQLite. A pre-configured database `agroagent.db` is provided in the `backend` folder. If you need to reset it, simply delete the file and it will be re-initialized on the first run (or via the `auth.py` sync logic).

### 5. Running the Project
Start the FastAPI server using Uvicorn:

```powershell
# Navigate to backend
cd backend

# Run the server
python main.py
```

The server will start at `http://127.0.0.1:8000`.

### 6. Accessing the Application
Open your browser and navigate to:
- **Landing Page**: [http://localhost:8000](http://localhost:8000)
- **Dashboard**: [http://localhost:8000/dashboard](http://localhost:8000/dashboard) (requires login)

---

## 🛠️ Modules & Agents
- **Linguist Hub**: Native language processing (Luganda/Swahili).
- **Sentinel Vision**: Satellite-based crop health monitoring.
- **Broker Agent**: Market price prediction and negotiation.
- **Trust Blockchain**: Credit scoring and DAO governance.
- **Impact Agent**: SDG and carbon credit tracking.

## 🎨 UI Aesthetics
The project uses a premium **Solarized Emerald** glassmorphism design with:
- **Futuristic Dark Mode**
- **Chart.js** dynamic data visualization
- **Leaflet.js** for GIS mapping
- **FontAwesome** pro-iconography

---
*Developed for AI Datafest 2026.*
