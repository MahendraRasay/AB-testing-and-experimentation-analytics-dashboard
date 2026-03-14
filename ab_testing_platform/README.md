# A/B Testing & Experimentation Analytics Platform

This project is a complete, portfolio-ready experimentation system that simulates how modern product teams evaluate changes with controlled experiments and statistical testing.

It implements the full lifecycle:

1. generate synthetic user/event data
2. assign users consistently to A/B variants
3. track event funnels and conversions
4. store data in MongoDB
5. compute experiment metrics
6. run statistical significance tests
7. visualize results in an interactive dashboard

---

## 1) Project Definition

An **A/B testing platform** compares two versions of a product experience:

- **Variant A (Control):** current version
- **Variant B (Treatment):** changed version

Goal: decide whether Variant B improves conversion using evidence, not guesswork.

Example experiment:

Changing checkout button color from blue (A) to green (B) improves purchases.

---

## 2) Core Experimentation Concepts

### A/B Testing
A randomized controlled experiment where users are split between A and B.

### Conversion Rate
\[
	ext{Conversion Rate} = \frac{\text{Conversions}}{\text{Visitors}}
\]

### Hypothesis Testing
- **Null Hypothesis ($H_0$):** no difference between A and B
- **Alternative Hypothesis ($H_1$):** B performs better than A

### p-value and Significance
- If `p-value < 0.05`, result is statistically significant at 95% confidence.

### Confidence Interval
95% CI gives the likely range of true conversion difference between B and A.

---

## 3) System Architecture

```text
User Simulation
      ↓
Experiment Assignment Engine
      ↓
Event Tracking System
      ↓
Experiment Data Storage
      ↓
Analytics Engine
      ↓
Statistical Testing Engine
      ↓
Experimentation Dashboard
```

---

## 4) Project Structure

```text
ab_testing_platform/
├── data/
│   ├── generate_data.py
│   ├── users.csv                  (generated)
│   └── experiment_events.csv      (generated)
├── backend/
│   ├── main.py
│   ├── experiment_routes.py
│   └── assignment_service.py
├── analytics/
│   ├── metrics.py
│   └── statistical_tests.py
├── database/
│   └── mongodb_connection.py
├── dashboard/
│   └── dashboard.py
├── requirements.txt
└── README.md
```

---

## 5) Functionality Breakdown

### A) Synthetic Dataset Generator
`data/generate_data.py` simulates realistic behavior with defaults:

- **users:** 5,000 (default)
- **events:** 15,000+ (typically ~17k with current weights)
- **variant split:** 50/50
- **country distribution:** USA 30%, India 25%, UK 15%, Germany 10%, Canada 10%, Other 10%
- **device distribution:** Mobile 60%, Desktop 35%, Tablet 5%
- **event types:** `page_view`, `product_view`, `add_to_cart`, `purchase`
- **events per user:** 1–5
- **conversion probabilities:** A ~5%, B ~7% (adjusted by user segments)

Converted users always include `purchase`; non-converted users never include `purchase`.

### B) Assignment Engine
`backend/assignment_service.py` uses deterministic hashing for stable user-to-variant assignment.

### C) Storage Layer
`database/mongodb_connection.py` loads and reads data from MongoDB.

Collections used:

- `experiments`
- `users`
- `events`
- `experiment_results`

### D) Analytics Engine
`analytics/metrics.py` computes:

- visitors per variant
- conversions per variant
- conversion rate per variant
- lift of B over A
- segment-level comparison (country/device/user_type)
- conversion trend over time

Lift formula:
\[
	ext{Lift} = \frac{\text{CR}_B - \text{CR}_A}{\text{CR}_A}
\]

### E) Statistical Testing Engine
`analytics/statistical_tests.py` runs a two-proportion Z-test and returns:

- z-score
- p-value
- 95% confidence interval for difference `(B - A)`
- significance decision (`p < 0.05`)

### F) Backend API
`backend/main.py` + `backend/experiment_routes.py` expose endpoints for:

- experiment creation/listing
- user assignment
- metrics/statistical results
- segment analysis
- timeline analysis

### G) Dashboard
`dashboard/dashboard.py` (Streamlit) includes:

- Experiment Overview
- Conversion Metrics
- Statistical Analysis
- Segment Analysis
- Experiment Timeline
- Final Decision Panel

---

## 6) Step-by-Step: How to Run the Project

### Step 0: Prerequisites

- Python 3.10+
- MongoDB running locally (or remote URI)
- VS Code terminal in project root

Optional environment variables:

- `MONGODB_URI` (default: `mongodb://localhost:27017`)
- `MONGODB_DB` (default: `ab_testing_platform`)

### Step 1: Open project root

```powershell
cd C:\Users\User\Desktop\AB_TESTING
```

### Step 2: Create virtual environment (if needed)

```powershell
python -m venv .venv
```

### Step 3: Activate virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```powershell
pip install -r ab_testing_platform/requirements.txt
```

### Step 5: Generate data and load MongoDB

Default 5,000 users:

```powershell
python -m ab_testing_platform.data.generate_data
```

Or explicit size:

```powershell
python -m ab_testing_platform.data.generate_data --num-users 5000
```

### Step 6: Verify MongoDB counts

```powershell
python -c "from ab_testing_platform.database.mongodb_connection import get_database; db=get_database(); print('users', db['users'].count_documents({})); print('events', db['events'].count_documents({})); print('experiments', db['experiments'].count_documents({})); print('experiment_results', db['experiment_results'].count_documents({}))"
```

Expected:

- `users` = 5000
- `events` = 15000+ (varies by simulation)

### Step 7: Start backend API

```powershell
python -m uvicorn ab_testing_platform.backend.main:app --host 127.0.0.1 --port 8000
```

Open docs:

- `http://127.0.0.1:8000/docs`

### Step 8: Start dashboard (new terminal)

```powershell
python -m streamlit run ab_testing_platform/dashboard/dashboard.py --server.port 8501
```

Open dashboard:

- `http://127.0.0.1:8501`

### Step 9: Quick health check

```powershell
Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/health | Select-Object -ExpandProperty Content
```

Should return:

```json
{"status":"ok"}
```

---

## 7) Backend Endpoints

- `POST /experiments/create`
- `GET /experiments`
- `POST /experiments/{experiment_id}/assign`
- `GET /experiments/{experiment_id}/metrics`
- `GET /experiments/{experiment_id}/segments?segment_by=device|country|user_type`
- `GET /experiments/{experiment_id}/timeline`

---

## 8) Common Troubleshooting

### Port already in use (8000 or 8501)
Service is likely already running in another terminal. Reuse existing URL or stop prior process and restart.

### Mongo shows unexpected counts
Check you are viewing:

- URI: `mongodb://localhost:27017`
- DB: `ab_testing_platform`
- Collection: `users` or `events`

### No data on dashboard
Run data generation again and ensure MongoDB is running:

```powershell
python -m ab_testing_platform.data.generate_data --num-users 5000
```

---

## 9) Final Outcome

This platform demonstrates how teams can design experiments, simulate product behavior, measure conversion impact, and make data-driven rollout decisions with statistical confidence.

---

## 10) UI Design System (Dashboard)

### Color Palette

- Primary: `#7367F0`
- Primary Hover: `#5E50EE`
- Primary Tint: `#EDEBFF`
- Variant B Teal: `#14B8A6`
- Positive: `#22C55E`
- Negative: `#EF4444`
- Warning: `#F59E0B`
- Neutral: `#9CA3AF`
- App Background: `#F8F8FB`
- Card Background: `#FFFFFF`

### Typography Scale

- Page Title: 30px, 800 weight
- Section Header: 18px, 700 weight
- Metric Value: 30px, 800 weight
- Metric Label: 12px, muted gray
- Statistical Details: monospace 12px

### Reusable UI Components

- `page_header(...)`
- `section_header(...)`
- `metric_card(...)`
- `info_card(...)`
- `stat_chip(...)`
- `mono_stat(...)`
- `decision_panel(...)`

These are implemented in `dashboard/components.py`, with design tokens and global styles in `dashboard/theme.py`.
