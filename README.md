# InsightFlow

A business analytics dashboard with a Python backend. Upload a CSV or Excel file and
InsightFlow profiles it, builds KPIs and charts, and generates a downloadable PDF report.
A one-click sample dataset shows the whole thing working instantly.

## Live demo

- App: https://insightflow-lac.vercel.app
- API health: https://insightflow-api-seven.vercel.app/api/health

Open the app and click **Load sample dataset**, or drop in your own spreadsheet.

![InsightFlow](docs/hero.png)

## What it does

- **Upload** a CSV or Excel file (drag and drop) up to 4 MB.
- **Auto-profiling** detects date, numeric and category columns and picks smart defaults.
- **KPIs**: total, average, record count, unique customers, month-over-month growth, best period.
- **Charts**: trend over time (area), breakdown by category (bar), share of total (donut).
- **Filters**: choose the measure, date and grouping columns; filter by date range and category.
- **PDF report** generated server-side with ReportLab (KPIs, charts and a data table).
- **Saved datasets** persist in MongoDB so you can reopen or delete them.
- English, Spanish and Portuguese, light and dark themes, responsive.

## Technology stack

| Layer | Technology |
| --- | --- |
| Frontend | Next.js 15 (App Router), TypeScript, Tailwind CSS, Recharts |
| Backend | Python, FastAPI |
| Data processing | pandas, openpyxl |
| PDF | ReportLab |
| Database | MongoDB Atlas (PyMongo) |
| i18n | next-intl (EN / ES / PT) |
| Hosting | Vercel (Next.js frontend + Python serverless backend) |

The frontend serves everything from one URL: `next.config` rewrites `/api/*` to the FastAPI
backend, so the browser only ever talks to the frontend origin.

## Project structure

```
insightflow/
  backend/            FastAPI service
    app/
      main.py         API routes (upload, analysis, report, CRUD)
      analysis.py     pandas KPIs and chart series
      profiling.py    column type detection and smart defaults
      pdf.py          ReportLab report builder
      sample.py       deterministic sample sales dataset
      db.py           MongoDB (PyMongo) client
    api/index.py      Vercel Python entry (ASGI app)
    scripts/          pipeline and live-DB tests
  frontend/           Next.js dashboard
    app/              layout and page
    components/       dashboard, charts, controls, upload, sidebar
    lib/              API client and formatting
    messages/         en / es / pt catalogs
```

## API

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | /api/health | Service and database health |
| POST | /api/datasets/upload | Upload a CSV/Excel file (multipart) |
| POST | /api/datasets/sample | Create the sample dataset |
| GET | /api/datasets | List saved datasets |
| GET | /api/datasets/{id} | Dataset profile and column info |
| GET | /api/datasets/{id}/analysis | KPIs and chart series (query: metric, date, dimension, from, to, filterValue) |
| GET | /api/datasets/{id}/report.pdf | Download the PDF report |
| DELETE | /api/datasets/{id} | Delete a dataset |

## Run locally

Backend (Python 3.12):

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env         # set MONGODB_URI to your Atlas connection string
uvicorn app.main:app --port 8000
```

Frontend:

```bash
cd frontend
npm install
cp .env.example .env.local   # API_PROXY_TARGET=http://127.0.0.1:8000
npm run dev                  # http://localhost:3000
```

## Tests

```bash
cd backend && source .venv/bin/activate
python scripts/test_pipeline.py   # profiling, analysis, filters, PDF (no DB)
python scripts/test_db.py         # live MongoDB round-trip
```
