from pathlib import Path
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.series import DataPoint
from openpyxl.chart.axis import ChartLines
from openpyxl.formatting.rule import FormulaRule

ROOT = Path(__file__).resolve().parents[1]
path = ROOT / "reports/financial_model/SaaS_Unit_Economics_Model.xlsx"

wb = load_workbook(path)
ws = wb["Executive Summary"]

NAVY = "173650"
TEAL = "25866C"
LIGHT = "EAF1F6"
WHITE = "FFFFFF"
GRAY = "64748B"
USD = '"$"#,##0.00'
RATIO = '0.00"x"'

# Reset the summary layout
ws.delete_rows(1, ws.max_row)
ws._charts.clear()
ws.freeze_panes = None
ws.sheet_view.showGridLines = False

for col in "ABCDEFGH":
    ws.column_dimensions[col].width = 15

for r in range(1, 38):
    ws.row_dimensions[r].height = 23

def band(area, value, bg, fg, size):
    ws.merge_cells(area)
    cell = ws[area.split(":")[0]]
    cell.value = value
    cell.fill = PatternFill("solid", fgColor=bg)
    cell.font = Font(
        name="Calibri", size=size,
        bold=True, color=fg
    )
    cell.alignment = Alignment(
        horizontal="center", vertical="center"
    )

band(
    "A1:H2",
    "BUFFER | SaaS Financial Intelligence",
    NAVY, WHITE, 22
)

band(
    "A3:H3",
    "Unit Economics | Illustrative management model",
    NAVY, WHITE, 11
)

cards = [
    ("A5:D5", "A6:D7", "CUSTOMER LIFETIME VALUE",
     "='Unit Economics'!B9", USD),

    ("E5:H5", "E6:H7", "LTV / CAC",
     "='Unit Economics'!B10", RATIO),

    ("A9:D9", "A10:D11", "SIMPLE PAYBACK",
     "='Unit Economics'!B11", '0.00" months"'),

    ("E9:H9", "E10:H11", "ADJUSTED PAYBACK",
     "='Unit Economics'!B16", '0" months"')
]

for label_area, value_area, label, formula, fmt in cards:
    band(label_area, label, LIGHT, GRAY, 11)
    band(value_area, formula, LIGHT, TEAL, 25)
    ws[value_area.split(":")[0]].number_format = fmt

# Dynamic KPI color
ws.conditional_formatting.add(
    "E6",
    FormulaRule(
        formula=["E6<INDIRECT(\"Assumptions!B6\")"],
        font=Font(color="BE6969", bold=True)
    )
)

# Scenario comparison chart
source = wb["Scenario Analysis"]

chart = BarChart()
chart.type = "col"
chart.title = "LTV/CAC by scenario"
chart.y_axis.title = "LTV/CAC"
chart.y_axis.scaling.min = 0
chart.y_axis.numFmt = '0.0"x"'
chart.y_axis.majorGridlines = ChartLines()

chart.x_axis.delete = False
chart.y_axis.delete = False
chart.x_axis.tickLblPos = "low"
chart.y_axis.tickLblPos = "nextTo"

chart.add_data(
    Reference(
        source, min_col=7,
        min_row=1, max_row=source.max_row
    ),
    titles_from_data=True
)

chart.set_categories(
    Reference(
        source, min_col=1,
        min_row=2, max_row=source.max_row
    )
)

colors = {
    "pessimistic": "BE6969",
    "base": "315B80",
    "optimistic": "25866C"
}

for i in range(2, source.max_row + 1):
    scenario = str(source.cell(i, 1).value).lower()
    point = DataPoint(idx=i-2)
    point.graphicalProperties.solidFill = colors.get(
        scenario, NAVY
    )
    chart.series[0].data_points.append(point)

chart.dataLabels = DataLabelList()
chart.dataLabels.showVal = True
chart.dataLabels.numFmt = RATIO
chart.dataLabels.dLblPos = "outEnd"

chart.legend = None
chart.width = 22
chart.height = 10
ws.add_chart(chart, "A13")

# Management thresholds
band(
    "A32:H32",
    "MANAGEMENT THRESHOLDS",
    NAVY, WHITE, 12
)

thresholds = [
    ("Maximum target CAC", "='Unit Economics'!B12", USD),
    ("Maximum monthly churn", "='Unit Economics'!B14", "0.00%"),
    ("Minimum gross margin", "='Unit Economics'!B15", "0.00%")
]

for r, (label, formula, fmt) in enumerate(
    thresholds, start=33
):
    band(f"A{r}:F{r}", label, LIGHT, NAVY, 12)
    band(f"G{r}:H{r}", formula, LIGHT, TEAL, 12)
    ws[f"G{r}"].number_format = fmt

band(
    "A37:H37",
    "Actual CAC and gross margin are unknown.",
    LIGHT, GRAY, 11
)

band(
    "A38:H38",
    "Scenario estimates are not reported Buffer financial results.",
    LIGHT, GRAY, 10
)

# Restore the original base assumptions
wb["Assumptions"]["B5"] = 120

wb.active = 0
wb.save(path)

print("EXCEL DASHBOARD STYLING: SUCCESS")
print("Output:", path)
