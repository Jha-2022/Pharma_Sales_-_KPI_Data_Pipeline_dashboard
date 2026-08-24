# Pharma Sales & KPI Data Pipeline

Full-stack pharma analytics pipeline: **Pandas ETL → SQLite warehouse → FastAPI API → React dashboard**.

## Architecture

```
┌─────────────────────┐     ┌──────────────────┐     ┌────────────────────┐
│  backend/etl/       │     │  pharma_dw.db    │     │  backend/api/      │
│  run_etl.py         │────▶│  (SQLite file)   │◀────│  (FastAPI REST)    │
│  (Pandas ETL)       │     │                  │     │  read-only layer   │
│  validates, cleans, │     │  fact_sales      │     │  queries warehouse │
│  builds star schema │     │  dim_* tables    │     └──────────┬─────────┘
└─────────────────────┘     └──────────────────┘                │
                                                                ▼
                                                      ┌──────────────────┐
                                                      │  frontend/       │
                                                      │  (React + Vite)  │
                                                      │  localhost:5173  │
                                                      └──────────────────┘
```

The dashboard is a **separate, read-only layer**. It never touches raw data or ETL logic — it only queries the finished warehouse via the API.

## Project Structure

```
pharma-pipeline-simple/
├── backend/
│   ├── data/                  # raw_sales.csv
│   ├── etl/
│   │   ├── generate_data.py   # synthetic raw data
│   │   └── run_etl.py         # extract → validate → load
│   ├── sql/schema.sql         # star schema DDL
│   ├── kpi/                   # optional CSV KPI exports
│   ├── api/                   # FastAPI read-only REST API
│   │   ├── main.py
│   │   ├── database.py
│   │   └── queries.py
│   ├── pharma_dw.db           # SQLite warehouse
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx            # dashboard layout
│   │   ├── api.js             # API client
│   │   └── components/        # charts, tables, filters
│   └── package.json
└── README.md
```

## Workflow

```
 STEP 1              STEP 2              STEP 3 (optional)    STEP 4
┌──────────┐       ┌──────────┐       ┌──────────┐       ┌──────────────┐
│ generate │  run  │ run_etl  │  run  │ run_kpis │  run  │ npm run dev  │
│ _data.py │ ────▶│   .py    │ ────▶│   .py    │ ────▶│ + uvicorn    │
└──────────┘       └──────────┘       └──────────┘       └──────┬───────┘
     │                  │                  │                    │
     ▼                  ▼                  ▼                    ▼
 raw_sales.csv    pharma_dw.db       KPI CSVs            React dashboard
 (messy data)     (clean star         (optional)          at localhost:5173
                   schema)
```

Once the dashboard exists, `run_kpis.py` is optional — the API computes KPIs live via SQL on each request.

## Setup

### Backend (Python)

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux
pip install -r requirements.txt
```

### Frontend (Node.js)

```bash
cd frontend
npm install
```

## Running the Pipeline

```bash
# 1. Generate sample raw data (5,450 rows, some intentionally messy)
cd backend
python etl/generate_data.py

# 2. Run ETL: validate, clean, build star schema, load into SQLite
python etl/run_etl.py

# 3. (Optional) Export KPI marts to CSV
python kpi/run_kpis.py
```

## Running the Dashboard

Open **two terminals**:

**Terminal 1 — Backend API** (from `backend/` with venv activated):

```bash
uvicorn api.main:app --reload --port 8000
```

**Terminal 2 — React frontend** (from `frontend/`):

```bash
npm run dev
```

Open **http://localhost:5173** in your browser.

## Dashboard Features

- **KPI summary cards** — Total Revenue, Units, Transactions, Regions
- **Revenue by Region** — bar chart
- **Rx vs OTC Split** — pie chart
- **QoQ Revenue Growth** — line chart by region
- **Top Products** — ranked table
- **Pharmacy Performance** — ranked table
- **Sidebar filters** — Region, Category, Date Range (live SQL filtering)

## API Endpoints

| Endpoint | Description |
|---|---|
| `GET /api/health` | Health check |
| `GET /api/filters` | Available filter options |
| `GET /api/summary` | KPI summary cards |
| `GET /api/revenue-by-region` | Regional revenue bar chart data |
| `GET /api/rx-otc-split` | Prescription vs OTC split |
| `GET /api/qoq-growth` | Quarter-over-quarter growth |
| `GET /api/top-products` | Top products by revenue |
| `GET /api/pharmacy-performance` | Pharmacy ranking |

All endpoints accept optional query params: `region`, `category`, `start_date`, `end_date`.

## Tech Stack

**Backend:** Python · Pandas · SQLite · FastAPI · Uvicorn  
**Frontend:** React · Vite · Recharts
