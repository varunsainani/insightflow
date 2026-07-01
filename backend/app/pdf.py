"""Build a branded PDF analytics report with ReportLab (pure Python, serverless-safe)."""

from datetime import datetime, timezone
from io import BytesIO

from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.linecharts import HorizontalLineChart
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.shapes import Drawing
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

BRAND = colors.HexColor("#6366F1")
BRAND_DARK = colors.HexColor("#4338CA")
INK = colors.HexColor("#1E293B")
MUTED = colors.HexColor("#64748B")
LINE = colors.HexColor("#E2E8F0")
PALETTE = [
    colors.HexColor("#6366F1"), colors.HexColor("#0EA5E9"), colors.HexColor("#10B981"),
    colors.HexColor("#F59E0B"), colors.HexColor("#EC4899"), colors.HexColor("#8B5CF6"),
    colors.HexColor("#14B8A6"),
]


def _fmt(v):
    if v is None:
        return "-"
    if isinstance(v, (int, float)):
        if float(v).is_integer():
            return f"{int(v):,}"
        return f"{v:,.2f}"
    return str(v)


def _bar(values, labels, width=440, height=190):
    d = Drawing(width, height)
    bc = VerticalBarChart()
    bc.x, bc.y = 32, 34
    bc.width, bc.height = width - 60, height - 56
    bc.data = [values]
    bc.categoryAxis.categoryNames = [str(l)[:14] for l in labels]
    bc.categoryAxis.labels.angle = 25
    bc.categoryAxis.labels.dy = -6
    bc.categoryAxis.labels.boxAnchor = "ne"
    bc.categoryAxis.labels.fontSize = 7
    bc.valueAxis.valueMin = 0
    bc.valueAxis.labels.fontSize = 7
    bc.bars[0].fillColor = BRAND
    bc.barWidth = 6
    d.add(bc)
    return d


def _line(values, labels, width=440, height=190):
    d = Drawing(width, height)
    lc = HorizontalLineChart()
    lc.x, lc.y = 34, 34
    lc.width, lc.height = width - 60, height - 56
    lc.data = [values]
    lc.categoryAxis.categoryNames = [str(l) for l in labels]
    lc.categoryAxis.labels.angle = 30
    lc.categoryAxis.labels.dy = -6
    lc.categoryAxis.labels.boxAnchor = "ne"
    lc.categoryAxis.labels.fontSize = 7
    lc.valueAxis.labels.fontSize = 7
    lc.lines[0].strokeColor = BRAND
    lc.lines[0].strokeWidth = 2
    d.add(lc)
    return d


def _pie(values, labels, width=440, height=190):
    d = Drawing(width, height)
    pie = Pie()
    pie.x, pie.y = 150, 15
    pie.width, pie.height = 160, 160
    pie.data = values
    pie.labels = [str(l)[:16] for l in labels]
    pie.sideLabels = True
    pie.slices.fontSize = 7
    pie.slices.strokeColor = colors.white
    pie.slices.strokeWidth = 1
    for i in range(len(values)):
        pie.slices[i].fillColor = PALETTE[i % len(PALETTE)]
    d.add(pie)
    return d


def build_report(name: str, analysis: dict, meta: dict | None = None) -> bytes:
    meta = meta or {}
    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        topMargin=1.8 * cm, bottomMargin=1.6 * cm, leftMargin=1.8 * cm, rightMargin=1.8 * cm,
        title=f"InsightFlow report - {name}",
    )
    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("h1", parent=styles["Title"], textColor=BRAND_DARK, fontSize=26, leading=30, spaceAfter=6, alignment=TA_LEFT)
    sub = ParagraphStyle("sub", parent=styles["Normal"], textColor=MUTED, fontSize=10, spaceAfter=2)
    h2 = ParagraphStyle("h2", parent=styles["Heading2"], textColor=INK, fontSize=13, spaceBefore=14, spaceAfter=6)
    normal = ParagraphStyle("n", parent=styles["Normal"], textColor=INK, fontSize=9)

    story = [Paragraph("InsightFlow", h1), Paragraph("Business analytics report", sub)]

    generated = datetime.now(timezone.utc).strftime("%d %b %Y")
    dr = analysis.get("dateRange")
    meta_bits = [f"Dataset: <b>{name}</b>", f"Generated: {generated}"]
    if meta.get("rowCount"):
        meta_bits.append(f"Records: {_fmt(meta['rowCount'])}")
    if dr:
        meta_bits.append(f"Period: {dr['min']} to {dr['max']}")
    story.append(Paragraph("&nbsp;&nbsp;|&nbsp;&nbsp;".join(meta_bits), sub))
    story.append(Spacer(1, 10))

    # KPI table
    kpis = analysis.get("kpis", [])
    if kpis:
        cells, row = [], []
        for k in kpis:
            val = _fmt(k.get("value"))
            if k.get("format") == "percent" and k.get("value") is not None:
                val = f"{k['value']:+.1f}%"
            label = str(k.get("label", "")).replace("_", " ").title()
            box = Table([[Paragraph(f"<font size=15><b>{val}</b></font>", normal)],
                         [Paragraph(f"<font color='#64748B' size=8>{label}</font>", normal)]],
                        colWidths=[3.9 * cm])
            box.setStyle(TableStyle([
                ("BOX", (0, 0), (-1, -1), 0.75, LINE),
                ("LINEBEFORE", (0, 0), (0, -1), 2.2, BRAND),
                ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
            ]))
            row.append(box)
            if len(row) == 3:
                cells.append(row)
                row = []
        if row:
            while len(row) < 3:
                row.append("")
            cells.append(row)
        kpi_table = Table(cells, colWidths=[4.3 * cm] * 3, hAlign="LEFT")
        kpi_table.setStyle(TableStyle([
            ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(kpi_table)

    def _safe(title, builder):
        try:
            drawing = builder()
        except Exception:
            return
        story.append(Paragraph(title, h2))
        story.append(drawing)

    trend = analysis.get("trend") or []
    if len(trend) >= 2:
        _safe("Trend over time", lambda: _line([p["value"] or 0 for p in trend], [p["period"] for p in trend]))

    by_dim = analysis.get("byDimension") or []
    if by_dim:
        _safe("Breakdown by category", lambda: _bar([d["value"] or 0 for d in by_dim], [d["label"] for d in by_dim]))

    share = analysis.get("share") or []
    if len(share) >= 2:
        _safe("Share of total", lambda: _pie([max(d["value"] or 0, 0) for d in share], [d["label"] for d in share]))

    # Data preview table
    table = analysis.get("table") or {}
    cols = table.get("columns") or []
    rows = table.get("rows") or []
    if cols and rows:
        story.append(Paragraph("Data preview", h2))
        header = [str(c)[:16] for c in cols][:8]
        body = [[_fmt(v) if isinstance(v, (int, float)) else (str(v)[:18] if v is not None else "-")
                 for v in r[:8]] for r in rows[:10]]
        data = [header] + body
        preview = Table(data, repeatRows=1)
        preview.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), BRAND),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTSIZE", (0, 0), (-1, -1), 7),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.4, LINE),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
            ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(preview)

    story.append(Spacer(1, 16))
    story.append(Paragraph("<font color='#94A3B8' size=8>Generated by InsightFlow</font>", normal))

    doc.build(story)
    return buf.getvalue()
