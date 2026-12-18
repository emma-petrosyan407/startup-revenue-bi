"""Audit the fixed historical extract without modifying source values."""
from pathlib import Path
from decimal import Decimal
from datetime import date
import csv
import json

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/raw/buffer_monthly_reported.csv"
OUT = ROOT / "reports/day01"
FIELDS = ["month", "published_date", "source_url", "mrr_usd", "arr_usd",
          "customers", "mau", "arpu_usd", "team_size", "net_income_usd",
          "bank_balance_usd", "mrr_mom_reported_pct", "mrr_definition"]
D = Decimal

def growth_pct(current, previous):
    if previous <= 0:
        raise ValueError("Prior MRR must be positive")
    return (current / previous - 1) * 100

def read_rows(path=SOURCE):
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            raise ValueError("Unexpected columns")
        return list(reader)

def audit(rows):
    expected = [f"{y}-{m:02d}-01" for y in (2024, 2025) for m in range(1, 13)]
    if [r["month"] for r in rows] != expected:
        raise ValueError("Months missing, duplicated, or out of order")
    flags = []
    def flag(r, check, observed, reference, detail):
        flags.append(dict(month=r["month"], check=check, observed=str(observed),
                          reference=str(reference), detail=detail, source_url=r["source_url"]))
    prev = None
    for r in rows:
        day = date.fromisoformat(r["month"])
        pub = date.fromisoformat(r["published_date"])
        if pub <= day or (pub.year, pub.month) == (day.year, day.month):
            raise ValueError(f"Unexpected publication date: {day}")
        if not r["source_url"].startswith("https://buffer.com/shareholders/"):
            raise ValueError(f"Unexpected source URL: {day}")
        if any(not r[k] for k in FIELDS):
            raise ValueError(f"Missing field: {day}")
        n = {k:D(r[k]) for k in FIELDS[3:-1]}
        if not all(v.is_finite() for v in n.values()):
            raise ValueError(f"Nonfinite value: {day}")
        for k in ("mrr_usd","arr_usd","customers","mau","team_size","arpu_usd"):
            if n[k] <= 0:
                raise ValueError(f"Nonpositive {k}: {day}")
        for k in ("customers","mau","team_size"):
            if n[k] != n[k].to_integral_value():
                raise ValueError(f"Noninteger {k}: {day}")
        if n["bank_balance_usd"] < 0:
            raise ValueError(f"Negative bank balance: {day}")
        required_basis = "period_end_cancellation" if r["month"] < "2025-08-01" else "immediate_cancellation"
        if r["mrr_definition"] != required_basis:
            raise ValueError(f"Unexpected MRR definition: {day}")
        mrr = n["mrr_usd"]
        arr = n["arr_usd"]
        if arr != mrr * 12:
            flag(r, "arr_vs_mrr_times_12", arr, mrr*12,
                 "Nonzero difference; small differences may be rounding.")
        arpu = mrr/n["customers"]
        if abs(n["arpu_usd"]-arpu) > D("0.02"):
            flag(r, "arpu_vs_mrr_per_customer", n["arpu_usd"], arpu.quantize(D("0.0001")),
                 "Difference exceeds $0.02 review threshold; investigate definition or revision.")
        if prev is not None:
            computed = growth_pct(mrr, D(prev["mrr_usd"]))
            if abs(computed-n["mrr_mom_reported_pct"]) > D("0.02"):
                flag(r, "mrr_mom_discrepancy_pp", n["mrr_mom_reported_pct"],
                     computed.quantize(D("0.0001")),
                     "Published and computed percentage changes differ by more than 0.02 percentage points.")
            if r["mrr_definition"] != prev["mrr_definition"]:
                flag(r, "mrr_definition_break", r["mrr_definition"], prev["mrr_definition"],
                     "Growth across this boundary is not economically comparable without restatement.")
        if r["month"] == "2024-04-01":
            flag(r, "source_internal_net_income_conflict", n["net_income_usd"], "50222",
                 "Narrative in the same report provides a different value. Source remains unchanged.")
        prev = r
    annual_2024 = sum(D(r["net_income_usd"]) for r in rows if r["month"].startswith("2024"))
    annual_2024_reported = D("202459")
    flags.append(dict(month="2024-FY", check="annual_net_income_reconciliation",
        observed=str(annual_2024), reference=str(annual_2024_reported),
        detail=f"Monthly headline sum minus later annual total = {annual_2024-annual_2024_reported}; unresolved.",
        source_url="https://buffer.com/shareholders/january-2025"))
    summary = {"structural_validation":"PASS", "records":len(rows), "columns":len(FIELDS),
        "period_start":rows[0]["month"], "period_end":rows[-1]["month"],
        "review_flags":len(flags), "mrr_definition_break":"2025-08",
        "annual_2024_monthly_headline_sum_usd":str(annual_2024),
        "annual_2024_later_report_usd":str(annual_2024_reported),
        "note":"Structural checks only. Flags require investigation. No raw source values changed."}
    return summary, flags

def main():
    summary, flags = audit(read_rows())
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT/"audit_summary.json").write_text(json.dumps(summary, indent=2)+"\n", encoding="utf-8")
    with (OUT/"audit_flags.csv").open("w", newline="", encoding="utf-8") as f:
        writer=csv.DictWriter(f, fieldnames=["month","check","observed","reference","detail","source_url"])
        writer.writeheader()
        writer.writerows(flags)
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()
