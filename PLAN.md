# InsightFlow — Build Plan

**Tagline:** Upload a spreadsheet, get an instant analytics dashboard and a downloadable PDF report.

A business analytics dashboard with a real Python backend. Drop in a CSV or Excel file
(sales, orders, customers), the backend crunches it with pandas, the dashboard shows KPIs
and charts, and you export a branded PDF report. Ships with a one-click sample dataset so a
reviewer sees the whole thing working instantly.

This is Workana portfolio project. It proves, in one deployed app: **Python, FastAPI, real
data processing (pandas), PDF generation (ReportLab), REST API design, and MongoDB (NoSQL)** —
a stack none of the current projects show together, and the first non-Postgres database.

## Stack (overrides the Postgres/Express playbook defaults on purpose)

| Layer | Choice |
| --- | --- |
| Frontend | Next.js (App Router) + TypeScript + Tailwind + Recharts |
| Backend | Python + FastAPI |
| Data | pandas + openpyxl (Excel read) |
| PDF | ReportLab (pure-Python graphics, no matplotlib) |
| Database | MongoDB Atlas (free M0, 512MB) via PyMongo |
| Hosting | All Vercel: Next frontend + FastAPI Python serverless |
| i18n / theme | next-intl EN/ES/PT, light/dark, responsive |

## Architecture (single public URL)

Browser talks only to the Next frontend. `next.config` rewrites `/api/*` to the FastAPI
service (`API_PROXY_TARGET`); the API client uses a same-origin empty base. The backend URL is
never exposed. Two Vercel projects: `insightflow` (frontend, rootDirectory=frontend) and
`insightflow-api` (backend, rootDirectory=backend, `@vercel/python`), both git-connected to
`varunsainani/insightflow` so pushes auto-deploy.

## Backend API (FastAPI, all under /api)

- `GET  /api/health` — service + DB health
- `POST /api/datasets/upload` — multipart CSV/Excel, parse + profile columns, store, return id
- `POST /api/datasets/sample` — create the baked-in realistic sales dataset
- `GET  /api/datasets` — list saved datasets
- `GET  /api/datasets/{id}` — profile: columns, types, inferred date/metric/dimension
- `GET  /api/datasets/{id}/analysis` — KPIs + chart series (query: metric, date, dimension, from, to)
- `GET  /api/datasets/{id}/report.pdf` — ReportLab PDF (KPIs + charts + table)
- `DELETE /api/datasets/{id}`

## Data model (MongoDB)

- `datasets`: `{ _id, name, createdAt, source: upload|sample, columns:[{name,type}], rowCount,
  rows:[...] (capped ~5000 for demo), inferred:{dateCol, metricCol, dimensionCols[]} }`

## Analysis (pandas)

- Column profiling: numeric / date / categorical auto-detection.
- KPIs: total of metric, orders (row count), average value, distinct customers (if present),
  best period, growth % vs previous period.
- Series: metric-by-month (trend line/area), metric-by-dimension (bar, top N), share (doughnut),
  count-by-category, top rows table.
- Filters: date range + dimension value.

## PDF (ReportLab)

Title page (InsightFlow, dataset name, date), KPI summary, charts via `reportlab.graphics`
(bar + line + pie — pure Python, serverless-safe, no matplotlib), and a data table.

## Frontend UX

- Landing: drag-and-drop upload zone + "Load sample dataset" button.
- Dashboard: KPI cards, Recharts charts, column-mapping selectors (metric/date/dimension),
  date + category filters, data preview table, "Download PDF", and a "Saved datasets" list.
- EN/ES/PT toggle, light/dark, responsive.

## Auth

None. This is a utility tool with a shared public workspace + sample data, which suits a data
dashboard better than a login wall. (Can add a demo login later if you want the SaaS feel.)

## Known constraints (planned around)

- **Vercel request body ~4.5MB** → cap uploads at 4MB; the sample dataset gives the full
  experience without an upload.
- **Serverless bundle < 250MB** → pandas + numpy + openpyxl + reportlab + pymongo fit; NO
  matplotlib (keeps it small and avoids serverless font/backend issues).
- **Atlas network access** open to 0.0.0.0/0 (Vercel has dynamic IPs); the connection string
  lives in the backend Vercel env only, never in the repo.
- **Local testing**: pandas analysis + PDF are tested in-process (no DB); MongoDB persistence
  is tested against Atlas (or a sandbox-disabled local mongod).

## Deliverables

- Repo `varunsainani/insightflow` (public), live Vercel URL, README, sample dataset.
- Landscape Workana screenshots (16:9 / 4:3) at the end.

## What I need from you (MongoDB Atlas — the only blocker for deploy)

Either:
- (a) Create a free Atlas account + M0 cluster and paste the SRV connection string
  (`mongodb+srv://user:pass@cluster.xxxx.mongodb.net/?...`), or
- (b) Create an Atlas API key (public + private) + give the org ID, and I provision the free
  M0 cluster, DB user, and network access myself via the Atlas Admin API.

I will start writing the code now (it does not need the live DB). Say **start** to confirm the
plan and I will build; deploy happens once the Atlas credential is in.
