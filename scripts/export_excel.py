from pathlib import Path
import pandas as pd
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]

df = pd.read_csv(
    ROOT / "data/processed/buffer_monthly_analytics.csv"
)

raw = pd.read_csv(
    ROOT / "data/raw/buffer_monthly_reported.csv"
)

audit = pd.read_csv(
    ROOT / "reports/day01/audit_flags.csv"
)

# Validate analytical dataset
assert df.shape == (24, 22)
assert df["month"].is_unique
assert (df["arr_calculated_usd"] == df["mrr_usd"] * 12).all()

august = df.loc[df["month"] == "2025-08-01"]
assert len(august) == 1
assert august["mrr_mom_comparable_pct"].isna().all()

latest = df.iloc[-1]

summary = pd.DataFrame([
    ["Reporting month", latest["month"], "Period"],
    ["MRR", latest["mrr_usd"], "USD"],
    ["ARR", latest["arr_calculated_usd"], "USD"],
    ["Paying customers", latest["customers"], "Customers"],
    ["ARPU", latest["arpu_calculated_usd"], "USD"],
    ["MRR MoM growth", latest["mrr_mom_comparable_pct"], "%"],
    ["Net income", latest["net_income_usd"], "USD"],
    ["Bank balance", latest["bank_balance_usd"], "USD"],
    ["Team size", latest["team_size"], "Employees"],
    ["Audit flags", len(audit), "Flags"]
], columns=["Metric", "Value", "Unit"])

methodology = pd.DataFrame([
    ["MRR", "Reported recurring monthly revenue"],
    ["ARR", "MRR multiplied by 12"],
    ["ARPU", "MRR divided by paying customers"],
    ["MoM growth", "Monthly relative change multiplied by 100"],
    ["YoY growth", "Annual change under comparable definitions"],
    ["Definition break", "August 2025 methodology change"],
    ["Cash change", "Change in bank balance, not cash flow"],
    ["Net income", "Reported value; reconciliation unresolved"],
    ["Missing values", "Unavailable or non-comparable metrics"],
    ["Limitations", "MRR is not recognized accounting revenue"]
], columns=["Metric", "Definition"])

output = ROOT / "reports/day01/Buffer_Financial_Analytics.xlsx"

with pd.ExcelWriter(output, engine="openpyxl") as writer:

    summary.to_excel(writer, sheet_name="Executive Summary", index=False)
    df.to_excel(writer, sheet_name="Monthly Analytics", index=False)
    raw.to_excel(writer, sheet_name="Source Data", index=False)
    audit.to_excel(writer, sheet_name="Data Quality", index=False)
    methodology.to_excel(writer, sheet_name="Methodology", index=False)

    for ws in writer.book.worksheets:
        ws.freeze_panes = "B2"
        ws.auto_filter.ref = ws.dimensions
        ws.sheet_view.showGridLines = False

        for cell in ws[1]:
            cell.fill = PatternFill("solid", fgColor="17365D")
            cell.font = Font(color="FFFFFF", bold=True)
            cell.alignment = Alignment(vertical="center")

        ws.row_dimensions[1].height = 28

        for col in ws.columns:
            width = max(len(str(c.value or "")) for c in col)
            letter = get_column_letter(col[0].column)
            ws.column_dimensions[letter].width = min(max(width + 3, 14), 65)

        for row in ws.iter_rows(min_row=2):
            for cell in row:
                if isinstance(cell.value, float):
                    cell.number_format = "#,##0.00"

print("ANALYTICS VALIDATION: SUCCESS")
print("EXCEL REPORT: SUCCESS")
print(output)
