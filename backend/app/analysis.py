"""Turn a stored dataset into KPIs and chart series with pandas."""

import numpy as np
import pandas as pd


def _num(v):
    """Coerce any numeric-ish value to a JSON-safe float (or None)."""
    try:
        if v is None:
            return None
        f = float(v)
        if pd.isna(f) or np.isinf(f):
            return None
        return round(f, 4)
    except (TypeError, ValueError):
        return None


def _cell(v):
    """Coerce a single cell to a JSON/BSON-safe primitive."""
    if v is None:
        return None
    if isinstance(v, pd.Timestamp):
        return v.strftime("%Y-%m-%d")
    try:
        if pd.isna(v):
            return None
    except (TypeError, ValueError):
        pass
    if isinstance(v, np.integer):
        return int(v)
    if isinstance(v, np.floating):
        return _num(v)
    if isinstance(v, np.bool_):
        return bool(v)
    if isinstance(v, (int, float, str, bool)):
        return v
    return str(v)


def _to_datetime(series: pd.Series) -> pd.Series:
    if pd.api.types.is_datetime64_any_dtype(series):
        return series
    for kwargs in ({"format": "mixed"}, {}):
        try:
            return pd.to_datetime(series, errors="coerce", **kwargs)
        except Exception:
            continue
    return pd.to_datetime(series, errors="coerce")


def build_frame(rows) -> pd.DataFrame:
    return pd.DataFrame(list(rows or []))


def analyze(
    df: pd.DataFrame,
    metric=None,
    date=None,
    dimension=None,
    customer=None,
    date_from=None,
    date_to=None,
    filter_value=None,
    top_n=8,
) -> dict:
    df = df.copy()

    has_metric = bool(metric and metric in df.columns)
    has_date = bool(date and date in df.columns)
    has_dim = bool(dimension and dimension in df.columns)

    if has_metric:
        df[metric] = pd.to_numeric(df[metric], errors="coerce")

    date_range = None
    if has_date:
        df[date] = _to_datetime(df[date])
        if df[date].notna().any():
            date_range = {
                "min": df[date].min().strftime("%Y-%m-%d"),
                "max": df[date].max().strftime("%Y-%m-%d"),
            }
        if date_from:
            df = df[df[date] >= pd.to_datetime(date_from, errors="coerce")]
        if date_to:
            df = df[df[date] <= pd.to_datetime(date_to, errors="coerce")]

    # Values available for the category filter dropdown (before we apply the filter).
    dimension_values = []
    if has_dim:
        dimension_values = [str(x) for x in df[dimension].dropna().unique()[:50]]
        if filter_value not in (None, "", "all") and filter_value in dimension_values:
            df = df[df[dimension].astype(str) == str(filter_value)]

    kpis = []
    if has_metric:
        kpis.append({"key": "total", "label": str(metric), "value": _num(df[metric].sum()), "format": "number"})
    kpis.append({"key": "records", "label": "records", "value": int(len(df)), "format": "integer"})
    if has_metric:
        kpis.append({"key": "average", "label": "average", "value": _num(df[metric].mean()), "format": "number"})
    if customer and customer in df.columns:
        kpis.append(
            {"key": "customers", "label": str(customer), "value": int(df[customer].nunique()), "format": "integer"}
        )

    # Trend (metric or record count by month)
    trend = []
    if has_date and df[date].notna().any():
        g = df.dropna(subset=[date]).copy()
        g["_period"] = g[date].dt.to_period("M").dt.to_timestamp()
        if has_metric:
            ser = g.groupby("_period")[metric].sum().sort_index()
        else:
            ser = g.groupby("_period").size().sort_index()
        trend = [{"period": p.strftime("%Y-%m"), "value": _num(v)} for p, v in ser.items()]
        if len(ser) >= 2 and ser.iloc[-2]:
            growth = (ser.iloc[-1] - ser.iloc[-2]) / ser.iloc[-2] * 100
            kpis.append({"key": "growth", "label": "growth", "value": _num(growth), "format": "percent"})
        if len(ser) >= 1:
            best = ser.idxmax()
            kpis.append(
                {"key": "best", "label": "best_period", "value": best.strftime("%b %Y"),
                 "format": "text", "numeric": _num(ser.max())}
            )

    # By-dimension (value + share + count)
    by_dimension, share, count_by_dimension = [], [], []
    if has_dim:
        if has_metric:
            ser = df.groupby(dimension)[metric].sum().sort_values(ascending=False)
        else:
            ser = df.groupby(dimension).size().sort_values(ascending=False)
        top = ser.head(top_n)
        by_dimension = [{"label": str(k), "value": _num(v)} for k, v in top.items()]

        top6 = ser.head(6)
        share = [{"label": str(k), "value": _num(v)} for k, v in top6.items()]
        if len(ser) > 6:
            other = ser.iloc[6:].sum()
            if other:
                share.append({"label": "Other", "value": _num(other)})

        cnt = df.groupby(dimension).size().sort_values(ascending=False).head(top_n)
        count_by_dimension = [{"label": str(k), "value": int(v)} for k, v in cnt.items()]

    # Data preview table
    preview = df.head(10)
    table = {
        "columns": [str(c) for c in preview.columns],
        "rows": [[_cell(v) for v in row] for row in preview.itertuples(index=False, name=None)],
    }

    return {
        "params": {
            "metric": metric if has_metric else None,
            "date": date if has_date else None,
            "dimension": dimension if has_dim else None,
            "customer": customer if (customer and customer in df.columns) else None,
            "from": date_from,
            "to": date_to,
            "filterValue": filter_value,
        },
        "kpis": kpis,
        "trend": trend,
        "byDimension": by_dimension,
        "share": share,
        "countByDimension": count_by_dimension,
        "dimensionValues": dimension_values,
        "dateRange": date_range,
        "table": table,
    }
