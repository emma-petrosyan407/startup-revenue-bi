from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.formatting.rule import CellIsRule
from openpyxl.chart import BarChart, Reference
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "reports/day03"
OUT = ROOT / "reports/financial_model"
OUT.mkdir(parents=True, exist_ok=True)

scenarios = pd.read_csv(
    DATA / "unit_economics_scenarios.csv"
)
actuals = pd.read_csv(
    DATA / "retention_actuals.csv"
)
sensitivity = pd.read_csv(
    DATA / "unit_economics_sensitivity.csv"
)

base = scenarios.loc[
    scenarios["scenario"].str.lower() == "base"
].iloc[0]

wb = Workbook()
wb.remove(wb.active)

for name in [
    "Executive Summary",
    "Historical Data",
    "Assumptions",
    "Unit Economics",
    "Scenario Analysis",
    "Sensitivity Analysis",
    "Methodology"
]:
    wb.create_sheet(name)

NAVY = "173650"
TEAL = "25866C"
BLUE = "E7F0FA"
GREEN = "DDF2E5"
RED = "FBE2E2"
USD = '"$"#,##0.00'
PCT = "0.00%"
RATIO = '0.00"x"'

# 1. Historical data

ws = wb["Historical Data"]
ws.append(list(actuals.columns))

for row in actuals.itertuples(index=False, name=None):
    ws.append([
        None if pd.isna(v) else v for v in row
    ])

ws.auto_filter.ref = ws.dimensions

# 2. Editable assumptions

ws = wb["Assumptions"]

ws.append(["Parameter", "Value", "Data status"])
ws.append([
    "ARPU", float(base["arpu_usd"]),
    "Reported December 2025"
])
ws.append([
    "Monthly churn", float(base["monthly_churn"]),
    "Reported December 2025"
])
ws.append([
    "Gross margin", float(base["gross_margin"]),
    "Scenario assumption"
])
ws.append([
    "CAC", float(base["cac_usd"]),
    "Scenario assumption"
])
ws.append([
    "Target LTV/CAC", 3,
    "Illustrative management target"
])

for r in range(2, 7):
    ws[f"B{r}"].fill = PatternFill(
        "solid", fgColor=BLUE
    )
    ws[f"B{r}"].font = Font(color="1755A5")

for r in [2, 5]:
    ws[f"B{r}"].number_format = USD

for r in [3, 4]:
    ws[f"B{r}"].number_format = PCT

ws["B6"].number_format = RATIO

for cell, minimum, maximum in [
    ("B2", 0.01, 1000000),
    ("B3", 0.000001, 1),
    ("B4", 0.000001, 1),
    ("B5", 0.01, 1000000),
    ("B6", 0.01, 100)
]:
    dv = DataValidation(
        type="decimal",
        operator="between",
        formula1=minimum,
        formula2=maximum
    )
    dv.showErrorMessage = True
    dv.errorTitle = "Invalid input"
    dv.error = "Enter a valid positive value."
    ws.add_data_validation(dv)
    dv.add(ws[cell])

# 3. Dynamic unit economics

ws = wb["Unit Economics"]
ws.append(["Metric", "Value"])

metrics = [
    ("ARPU", "=Assumptions!B2", USD),
    ("Monthly churn", "=Assumptions!B3", PCT),
    ("Gross margin", "=Assumptions!B4", PCT),
    ("CAC", "=Assumptions!B5", USD),
    ("Monthly retention", "=1-B3", PCT),
    ("Expected lifetime", "=1/B3", "0.00"),
    ("Monthly gross profit", "=B2*B4", USD),
    ("Modeled LTV", "=B8/B3", USD),
    ("LTV/CAC", "=B9/B5", RATIO),
    ("Simple payback", "=B5/B8", "0.00"),
    ("Maximum target CAC",
     "=B9/Assumptions!B6", USD),
    ("Lifetime profit less CAC",
     "=B9-B5", USD),
    ("Maximum target churn",
     "=B8/(B5*Assumptions!B6)", PCT),
    ("Minimum target margin",
     "=B5*B3*Assumptions!B6/B2", PCT),
    ("Adjusted payback",
     '=IF(B5>=B9,"Not reached",'
     'IF(B3=1,1,ROUNDUP('
     'LN(1-B5/B9)/LN(1-B3),0)))', "0")
]

for metric, formula, fmt in metrics:
    ws.append([metric, formula])
    ws.cell(ws.max_row, 2).number_format = fmt

# 4. Scenario analysis

ws = wb["Scenario Analysis"]

ws.append([
    "Scenario", "ARPU", "Churn", "Gross margin",
    "CAC", "LTV", "LTV/CAC", "Payback",
    "Adjusted payback"
])

for r, (_, s) in enumerate(
    scenarios.iterrows(), start=2
):
    ws.append([
        s["scenario"],
        float(s["arpu_usd"]),
        float(s["monthly_churn"]),
        float(s["gross_margin"]),
        float(s["cac_usd"]),
        f"=B{r}*D{r}/C{r}",
        f"=F{r}/E{r}",
        f"=E{r}/(B{r}*D{r})",
        f'=IF(E{r}>=F{r},"Not reached",'
        f'IF(C{r}=1,1,ROUNDUP('
        f'LN(1-E{r}/F{r})/LN(1-C{r}),0)))'
    ])

    for col in ["B", "E", "F"]:
        ws[f"{col}{r}"].number_format = USD

    for col in ["C", "D"]:
        ws[f"{col}{r}"].number_format = PCT

    ws[f"G{r}"].number_format = RATIO
    ws[f"H{r}"].number_format = "0.00"

# 5. Sensitivity heatmap

ws = wb["Sensitivity Analysis"]

cac_values = sorted(sensitivity["cac_usd"].unique())
churn_values = sorted(
    sensitivity["monthly_churn"].unique()
)

ws.append(["Churn / CAC"] + [
    float(v) for v in cac_values
])

for col in range(2, len(cac_values) + 2):
    ws.cell(1, col).number_format = USD

for r, churn in enumerate(churn_values, start=2):
    ws.cell(r, 1, float(churn))
    ws.cell(r, 1).number_format = PCT

    for c in range(2, len(cac_values) + 2):
        letter = get_column_letter(c)

        ws.cell(
            r, c,
            f"=Assumptions!$B$2*"
            f"Assumptions!$B$4/"
            f"($A{r}*{letter}$1)"
        ).number_format = RATIO

area = (
    f"B2:{get_column_letter(len(cac_values)+1)}"
    f"{len(churn_values)+1}"
)

ws.conditional_formatting.add(
    area,
    CellIsRule(
        operator="greaterThanOrEqual",
        formula=["Assumptions!$B$6"],
        fill=PatternFill("solid", fgColor=GREEN)
    )
)

ws.conditional_formatting.add(
    area,
    CellIsRule(
        operator="lessThan",
        formula=["Assumptions!$B$6"],
        fill=PatternFill("solid", fgColor=RED)
    )
)

# 6. Executive summary

ws = wb["Executive Summary"]
ws.append(["BUFFER | Unit Economics", "Base case"])

for label, formula, fmt in [
    ("Modeled LTV", "='Unit Economics'!B9", USD),
    ("LTV/CAC", "='Unit Economics'!B10", RATIO),
    ("Simple payback", "='Unit Economics'!B11", "0.00"),
    ("Adjusted payback", "='Unit Economics'!B16", "0"),
    ("Maximum target CAC", "='Unit Economics'!B12", USD),
    ("Maximum target churn", "='Unit Economics'!B14", PCT),
    ("Minimum target margin", "='Unit Economics'!B15", PCT)
]:
    ws.append([label, formula])
    ws.cell(ws.max_row, 2).number_format = fmt

ws.append(["Data status", "Illustrative scenario"])

chart = BarChart()
chart.title = "LTV/CAC by scenario"
chart.y_axis.title = "LTV/CAC"
chart.add_data(
    Reference(
        wb["Scenario Analysis"],
        min_col=7, min_row=1,
        max_row=len(scenarios)+1
    ),
    titles_from_data=True
)
chart.set_categories(
    Reference(
        wb["Scenario Analysis"],
        min_col=1, min_row=2,
        max_row=len(scenarios)+1
    )
)
chart.style = 10
chart.legend = None
chart.width = 20
chart.height = 11
ws.add_chart(chart, "A12")

# 7. Methodology and limitations

ws = wb["Methodology"]
ws.append(["Topic", "Definition / limitation"])

for row in [
    ("Source", "https://buffer.com/open"),
    ("Source documentation", "docs/DAY03_DASHBOARD_SOURCES.md"),
    ("Historical period", "August–December 2025"),
    ("LTV", "ARPU × Gross Margin / Monthly Churn"),
    ("CAC", "Customer acquisition cost"),
    ("Retention", "1 minus monthly churn"),
    ("Simple payback", "CAC / Monthly Gross Profit"),
    ("Adjusted payback", "Cumulative expected gross profit with constant churn"),
    ("Model assumptions", "Constant ARPU, margin and churn; no discounting"),
    ("Missing actuals", "Actual CAC and gross margin are unknown"),
    ("Reported LTV", "Not necessarily comparable with modeled gross-profit LTV"),
    ("Target ratio", "3x is an illustrative management target"),
    ("MRR reconciliation", "Unresolved source differences: $322.46 and -$187.54"),
    ("Sensitivity", "Churn and CAC vary; ARPU and margin follow Assumptions"),
    ("Editable inputs", "Blue cells on the Assumptions sheet")
]:
    ws.append(row)

# 8. Professional formatting

for ws in wb.worksheets:
    ws.freeze_panes = "B2"
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = NAVY

    for cell in ws[1]:
        cell.fill = PatternFill("solid", fgColor=NAVY)
        cell.font = Font(color="FFFFFF", bold=True)
        cell.alignment = Alignment(
            vertical="center", wrap_text=True
        )

    ws.row_dimensions[1].height = 32

    for col in ws.columns:
        letter = col[0].column_letter
        width = max(
            len(str(cell.value or ""))
            if cell.data_type != "f" else 15
            for cell in col
        )
        ws.column_dimensions[letter].width = min(
            max(width + 3, 16), 40
        )

    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="center")

ws = wb["Methodology"]
ws.column_dimensions["B"].width = 75

for row in ws.iter_rows(min_row=2):
    row[1].alignment = Alignment(wrap_text=True)
    ws.row_dimensions[row[0].row].height = 32

path = OUT / "SaaS_Unit_Economics_Model.xlsx"
wb.save(path)

print("EXCEL FINANCIAL MODEL: SUCCESS")
print("Sheets:", len(wb.sheetnames))
print("Scenarios:", len(scenarios))
print("Sensitivity combinations:",
      len(cac_values) * len(churn_values))
print("Output:", path)
