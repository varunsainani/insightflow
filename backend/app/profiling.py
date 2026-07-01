"""Column type detection and smart defaults for an uploaded dataset."""

import pandas as pd

DATE_HINTS = ("date", "time", "day", "month", "year", "created", "timestamp", "period")
METRIC_HINTS = (
    "revenue", "amount", "sales", "total", "price", "cost", "value", "profit",
    "spend", "sum", "gmv", "income",
)
CUSTOMER_HINTS = ("customer", "client", "user", "email", "account", "buyer", "member")
DIMENSION_HINTS = (
    "category", "region", "product", "segment", "channel", "type", "status",
    "country", "city", "department", "team", "source", "plan",
)


def _try_to_datetime(series: pd.Series) -> pd.Series:
    for kwargs in ({"format": "mixed"}, {}):
        try:
            return pd.to_datetime(series, errors="coerce", **kwargs)
        except Exception:
            continue
    return pd.to_datetime(series, errors="coerce")


def _is_datetime(series: pd.Series) -> bool:
    if pd.api.types.is_datetime64_any_dtype(series):
        return True
    if not (series.dtype == object or pd.api.types.is_string_dtype(series)):
        return False
    sample = series.dropna().head(50)
    if sample.empty:
        return False
    # Avoid treating plain integers (e.g. an id column) as dates.
    if sample.astype(str).str.fullmatch(r"\d+(\.\d+)?").mean() > 0.8:
        return False
    parsed = _try_to_datetime(sample)
    return float(parsed.notna().mean()) >= 0.8


def column_type(series: pd.Series) -> str:
    if pd.api.types.is_bool_dtype(series):
        return "categorical"
    if pd.api.types.is_numeric_dtype(series):
        return "numeric"
    if _is_datetime(series):
        return "datetime"
    n = len(series)
    nunique = series.nunique(dropna=True)
    if n and (nunique <= 50 or nunique / n < 0.5):
        return "categorical"
    return "text"


def _pick(cols, hints):
    for hint in hints:
        for col in cols:
            if hint in str(col).lower():
                return col
    return None


def profile(df: pd.DataFrame) -> dict:
    columns = [{"name": str(c), "type": column_type(df[c])} for c in df.columns]
    types = {c["name"]: c["type"] for c in columns}

    datetime_cols = [c for c, t in types.items() if t == "datetime"]
    numeric_cols = [c for c, t in types.items() if t == "numeric"]
    categorical_cols = [c for c, t in types.items() if t == "categorical"]

    date_col = _pick(datetime_cols, DATE_HINTS) or (datetime_cols[0] if datetime_cols else None)
    metric_col = _pick(numeric_cols, METRIC_HINTS) or (numeric_cols[0] if numeric_cols else None)
    customer_col = _pick([str(c) for c in df.columns], CUSTOMER_HINTS)
    default_dim = _pick(categorical_cols, DIMENSION_HINTS) or (
        categorical_cols[0] if categorical_cols else None
    )

    return {
        "columns": columns,
        "inferred": {
            "dateCol": date_col,
            "metricCol": metric_col,
            "customerCol": customer_col,
            "defaultDimension": default_dim,
            "dimensionCols": categorical_cols,
            "numericCols": numeric_cols,
            "dateCols": datetime_cols,
        },
    }
