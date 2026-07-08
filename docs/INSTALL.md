# Installation & Workspace Setup Manual

This document provides step-by-step instructions to configure the **BioMed Vision Suite** developer environment.

Developed by: **Reshma**

---

## 1. Prerequisites

Ensure you have the following software installed locally:
* **Python 3.10+** (with pip)
* **Node.js 18+** (with npm)
* **PostgreSQL 14+** (running instance)
* **Redis 6+** (running instance)

---

## 2. Backend Setup

1. Navigate to the backend directory:
   ```powershell
   cd C:\Users\reshm\biomedical-image-platform\backend
   ```
2. Create and activate a Python virtual environment:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
3. Install package dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Configure the environment variables. Create a `.env` file under the `backend/` directory:
   ```env
   SECRET_KEY=8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92
   POSTGRES_SERVER=localhost
   POSTGRES_USER=postgres
   POSTGRES_PASSWORD=postgres
   POSTGRES_DB=biomed_db
   POSTGRES_PORT=5432
   REDIS_HOST=localhost
   REDIS_PORT=6379
   ```

---

## 3. Database Migration & Seeding

Before running the API server, migrate the database schemas and populate default researcher profiles along with mock physical medical scans:

```powershell
# While virtual environment is active in the backend directory
python seed.py
```
This will automatically generate three mock files inside `backend/data/uploads/` and index them in your PostgreSQL schema:
* `mock_brain_mri.png`
* `mock_chest_xray.png`
* `mock_cell_microscopy.png`

---

## 4. Frontend Setup

1. Navigate to the frontend directory:
   ```powershell
   cd C:\Users\reshm\biomedical-image-platform\frontend
   ```
2. Install Node package dependencies:
   ```powershell
   npm install
   ```

---

## 5. Running the Application locally

To start development servers:

* **Backend server**:
  ```powershell
  cd C:\Users\reshm\biomedical-image-platform\backend
  .\venv\Scripts\Activate.ps1
  uvicorn app.main:app --reload
  ```
  FastAPI will launch the gateway at `http://localhost:8000`. You can inspect automated Swagger docs at `http://localhost:8000/docs`.

* **Frontend server**:
  ```powershell
  cd C:\Users\reshm\biomedical-image-platform\frontend
  npm run dev
  ```
  Vite will launch the hot-reload React panel at `http://localhost:5173`.

---

## 6. Running Unit & Integration Tests

Verify backend operations using pytest:

```powershell
cd C:\Users\reshm\biomedical-image-platform\backend
.\venv\Scripts\Activate.ps1
pytest tests -v --cov=app
```
This executes the test suite verifying:
* Computer vision preprocessing, image formatting, and metadata headers.
* Isolated database User, Project, and Image CRUD cycles.
* API routing and openapi schemas.
