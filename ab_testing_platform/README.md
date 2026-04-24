# A/B Testing & Experimentation Analytics Platform

End-to-end experimentation project with:

1. Python backend API (FastAPI)
2. Analytics/statistical engine
3. MongoDB storage
4. React frontend dashboard (Vite)

This README explains how to run everything from scratch on Windows.

## 1) Current Architecture

```text
root/
├── ab_testing_platform/         # Python package (backend, analytics, data, db)
└── frontend/                    # React + Vite UI
```

## 2) Prerequisites

Install these first:

1. Python 3.10+
2. Node.js + npm
3. MongoDB (local service or Atlas)

Optional environment variables:

1. `MONGODB_URI` (default `mongodb://localhost:27017`)
2. `MONGODB_DB` (default `ab_testing_platform`)

## 3) Setup From Scratch

Run commands from the workspace root:

```powershell
cd "C:\Users\User\Desktop\AB Testing and Experimentation Analytics Dashboard"
```

### 3.1 Create and activate Python environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3.2 Install backend dependencies

```powershell
pip install -r ab_testing_platform/requirements.txt
```

### 3.3 Generate dataset and load MongoDB

```powershell
python -m ab_testing_platform.data.generate_data --num-users 5000
```

### 3.4 Install frontend dependencies

```powershell
cd frontend
npm install
cd ..
```

## 4) Run The Project

Use 2 terminals.

### Terminal 1: Backend API

```powershell
cd "C:\Users\User\Desktop\AB Testing and Experimentation Analytics Dashboard"
.\.venv\Scripts\Activate.ps1
python -m uvicorn ab_testing_platform.backend.main:app --host 127.0.0.1 --port 8000
```

Backend URLs:

1. Health: `http://127.0.0.1:8000/health`
2. Docs: `http://127.0.0.1:8000/docs`

### Terminal 2: React Frontend

```powershell
cd "C:\Users\User\Desktop\AB Testing and Experimentation Analytics Dashboard\frontend"
npm run dev
```

Frontend URL:

1. `http://127.0.0.1:5173`

## 5) Verify Everything Is Working

From any terminal:

```powershell
Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/health | Select-Object -ExpandProperty StatusCode
Invoke-WebRequest -UseBasicParsing http://127.0.0.1:5173 | Select-Object -ExpandProperty StatusCode
```

Expected:

1. Backend returns `200`
2. Frontend returns `200`

## 6) API Endpoints

1. `POST /experiments/create`
2. `GET /experiments`
3. `POST /experiments/{experiment_id}/assign`
4. `GET /experiments/{experiment_id}/metrics`
5. `GET /experiments/{experiment_id}/segments?segment_by=device|country|user_type`
6. `GET /experiments/{experiment_id}/timeline`

## 7) Common Issues

### Port already in use

If `8000` or `5173` is already used, stop old processes or run a different port.

### Frontend shows no data

1. Confirm backend is running on `127.0.0.1:8000`
2. Regenerate data:

```powershell
python -m ab_testing_platform.data.generate_data --num-users 5000
```

### MongoDB connection issues

1. Confirm MongoDB service is running
2. Confirm `MONGODB_URI`/`MONGODB_DB` values

## 8) Notes

1. This project now uses React for UI.
2. Legacy Streamlit UI code has been removed.
