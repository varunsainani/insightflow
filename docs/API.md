# InsightFlow API reference

FastAPI backend. The Next.js frontend proxies `/api/*` to it. No authentication: the app is a public analytics tool. Uploaded and sample datasets persist in MongoDB. Bodies and responses are JSON except the PDF report.

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | Liveness plus a MongoDB ping: `{ status, db: "up" \| "down" }`. |
| POST | `/api/datasets/upload` | Upload a CSV or Excel file (multipart `file`, up to 4 MB). Profiles the columns and stores the dataset. |
| POST | `/api/datasets/sample` | Generate and store the built-in sample sales dataset. |
| GET | `/api/datasets` | List saved datasets (metadata only). |
| GET | `/api/datasets/{id}` | Dataset metadata plus a few sample rows. |
| GET | `/api/datasets/{id}/analysis` | KPIs, trend, breakdown by category, and share, with optional filters. |
| GET | `/api/datasets/{id}/report.pdf` | Server-rendered PDF report (ReportLab): KPIs, charts, and a data table. |
| DELETE | `/api/datasets/{id}` | Delete a dataset. |

## Analysis query parameters

`GET /api/datasets/{id}/analysis` accepts optional query parameters to control the view:

| Param | Meaning |
|---|---|
| `metric` | the numeric column to measure |
| `date` | the date column for the trend |
| `dimension` | the category column to break down by |
| `from`, `to` | date range filter |
| `filterValue` | restrict to one category value |

The response includes `kpis` (total, average, records, unique customers, growth, best period), `trend` (over time), `byDimension` and `share` (category breakdown), `dimensionValues`, `dateRange`, and a `table` sample.
