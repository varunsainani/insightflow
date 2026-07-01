"""InsightFlow API - upload a spreadsheet, get analytics and a PDF report."""

from datetime import datetime, timezone
from io import BytesIO

import pandas as pd
from bson import ObjectId
from bson.errors import InvalidId
from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from . import analysis, config, db, pdf, profiling, sample

app = FastAPI(title="InsightFlow API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------------------------------- helpers
def _clean_frame(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    df = df.dropna(axis=1, how="all")          # drop empty columns
    df = df.loc[:, [c for c in df.columns if c and not str(c).startswith("Unnamed")]]
    df = df.dropna(axis=0, how="all")          # drop empty rows
    return df


def _rows_for_storage(df: pd.DataFrame) -> list[dict]:
    return [{str(k): analysis._cell(v) for k, v in rec.items()} for rec in df.to_dict("records")]


def _store_and_profile(name: str, df: pd.DataFrame, source: str) -> dict:
    df = _clean_frame(df)
    if df.empty or len(df.columns) == 0:
        raise HTTPException(status_code=400, detail="The file has no readable rows or columns.")

    truncated = False
    if len(df) > config.MAX_ROWS:
        df = df.head(config.MAX_ROWS)
        truncated = True

    prof = profiling.profile(df)
    doc = {
        "name": name,
        "source": source,
        "createdAt": datetime.now(timezone.utc),
        "columns": prof["columns"],
        "inferred": prof["inferred"],
        "rowCount": int(len(df)),
        "truncated": truncated,
        "rows": _rows_for_storage(df),
    }
    result = db.datasets().insert_one(doc)
    return {
        "id": str(result.inserted_id),
        "name": name,
        "source": source,
        "rowCount": int(len(df)),
        "truncated": truncated,
        "columns": prof["columns"],
        "inferred": prof["inferred"],
    }


def _oid(dataset_id: str) -> ObjectId:
    try:
        return ObjectId(dataset_id)
    except (InvalidId, TypeError):
        raise HTTPException(status_code=400, detail="Invalid dataset id.")


def _find(dataset_id: str) -> dict:
    doc = db.datasets().find_one({"_id": _oid(dataset_id)})
    if not doc:
        raise HTTPException(status_code=404, detail="Dataset not found.")
    return doc


def _meta(doc: dict) -> dict:
    created = doc.get("createdAt")
    return {
        "id": str(doc["_id"]),
        "name": doc.get("name"),
        "source": doc.get("source"),
        "rowCount": doc.get("rowCount", 0),
        "truncated": doc.get("truncated", False),
        "columns": doc.get("columns", []),
        "inferred": doc.get("inferred", {}),
        "createdAt": created.isoformat() if isinstance(created, datetime) else created,
    }


def _resolve(doc: dict, metric, date, dimension):
    inf = doc.get("inferred", {})
    return (
        metric or inf.get("metricCol"),
        date or inf.get("dateCol"),
        dimension or inf.get("defaultDimension"),
        inf.get("customerCol"),
    )


# --------------------------------------------------------------------------- routes
@app.get("/api/health")
def health():
    return {"status": "ok", "db": "up" if db.ping() else "down"}


@app.post("/api/datasets/upload")
async def upload(file: UploadFile = File(...)):
    contents = await file.read()
    if len(contents) > config.MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"File is too large. Maximum is {config.MAX_UPLOAD_BYTES // (1024 * 1024)} MB.",
        )
    name = (file.filename or "dataset").rsplit("/", 1)[-1]
    try:
        if name.lower().endswith((".xlsx", ".xls")):
            df = pd.read_excel(BytesIO(contents))
        else:
            df = pd.read_csv(BytesIO(contents))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not read the file: {exc}")
    return _store_and_profile(name, df, source="upload")


@app.post("/api/datasets/sample")
def create_sample():
    df = pd.DataFrame(sample.generate())
    return _store_and_profile("Sample sales dataset", df, source="sample")


@app.get("/api/datasets")
def list_datasets():
    cursor = db.datasets().find({}, {"rows": 0}).sort("createdAt", -1).limit(100)
    return [_meta(d) for d in cursor]


@app.get("/api/datasets/{dataset_id}")
def get_dataset(dataset_id: str):
    doc = _find(dataset_id)
    out = _meta(doc)
    out["sampleRows"] = doc.get("rows", [])[:10]
    return out


@app.get("/api/datasets/{dataset_id}/analysis")
def get_analysis(
    dataset_id: str,
    metric: str | None = None,
    date: str | None = None,
    dimension: str | None = None,
    date_from: str | None = Query(None, alias="from"),
    date_to: str | None = Query(None, alias="to"),
    filterValue: str | None = None,
):
    doc = _find(dataset_id)
    metric, date, dimension, customer = _resolve(doc, metric, date, dimension)
    frame = analysis.build_frame(doc.get("rows", []))
    return analysis.analyze(
        frame, metric=metric, date=date, dimension=dimension, customer=customer,
        date_from=date_from, date_to=date_to, filter_value=filterValue,
    )


@app.get("/api/datasets/{dataset_id}/report.pdf")
def get_report(
    dataset_id: str,
    metric: str | None = None,
    date: str | None = None,
    dimension: str | None = None,
    date_from: str | None = Query(None, alias="from"),
    date_to: str | None = Query(None, alias="to"),
    filterValue: str | None = None,
):
    doc = _find(dataset_id)
    metric, date, dimension, customer = _resolve(doc, metric, date, dimension)
    frame = analysis.build_frame(doc.get("rows", []))
    result = analysis.analyze(
        frame, metric=metric, date=date, dimension=dimension, customer=customer,
        date_from=date_from, date_to=date_to, filter_value=filterValue,
    )
    pdf_bytes = pdf.build_report(doc.get("name", "dataset"), result, meta={"rowCount": doc.get("rowCount")})
    filename = "insightflow-report.pdf"
    return StreamingResponse(
        BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.delete("/api/datasets/{dataset_id}")
def delete_dataset(dataset_id: str):
    result = db.datasets().delete_one({"_id": _oid(dataset_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Dataset not found.")
    return {"ok": True}
