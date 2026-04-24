# A/B Testing and Experimentation Analytics Dashboard

A full-stack analytics project for running and evaluating A/B tests, with:

- FastAPI backend API
- Statistical analysis engine (lift, significance testing, segmentation)
- MongoDB persistence
- React + TypeScript frontend dashboard (Vite)

## Repository Layout

- `ab_testing_platform/` - Python backend package and analytics modules
- `frontend/` - React dashboard application

## Prerequisites

- Python 3.10+
- Node.js 18+
- MongoDB (local instance or Atlas)

## Quick Start

### 1. Clone and enter the repository

```powershell
git clone <your-repo-url>
cd "AB Testing and Experimentation Analytics Dashboard"
```

### 2. Create Python environment and install backend dependencies

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r ab_testing_platform/requirements.txt
```

### 3. Install frontend dependencies

```powershell
cd frontend
npm install
cd ..
```

### 4. Generate sample data

```powershell
python -m ab_testing_platform.data.generate_data --num-users 5000
```

### 5. Run the backend (terminal 1)

```powershell
.\.venv\Scripts\python.exe -m uvicorn ab_testing_platform.backend.main:app --host 127.0.0.1 --port 8000
```

### 6. Run the frontend (terminal 2)

```powershell
cd frontend
npm run dev
```

## Local URLs

- Frontend: http://127.0.0.1:5173
- Backend health: http://127.0.0.1:8000/health
- Backend docs: http://127.0.0.1:8000/docs

## Environment Variables

Copy `.env.example` to `.env` and adjust as needed.

- `MONGODB_URI` (default: `mongodb://localhost:27017`)
- `MONGODB_DB` (default: `ab_testing_platform`)

## First GitHub Upload Checklist

- Ensure `.venv/` and `frontend/node_modules/` are not tracked
- Confirm no secrets in source files or committed `.env` files
- Commit with clear message, for example: `Initial commit: A/B testing analytics dashboard`
- Add repository topics and description on GitHub for discoverability

## License

MIT License (see `LICENSE`).
