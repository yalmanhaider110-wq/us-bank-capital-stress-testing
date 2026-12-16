"""Rebuild all figures and data exhibits, or price one endpoint shock."""
import argparse
import csv
import json
from pathlib import Path

from model import Endpoint, attribute, capital_gap_bounds, scenario

ROOT = Path(__file__).resolve().parent


def read_table(name):
    with (ROOT / "data" / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def write_table(path, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: round(val, 8) if isinstance(val, float) else val
                             for key, val in row.items()})


def endpoints():
    rows = read_table("endpoints.csv")
    return {r["model"]: Endpoint(float(r["end_pct"]), float(r["end_rwa_bn"])) for r in rows}


def income_bridge():
    rows = []
    for item in read_table("income.csv"):
        sign = int(item["sign_in_income"])
        bank = sign * float(item["company_usd_m"]) / 1000
        fed = sign * float(item["fed_usd_bn"])
        rows.append({"item": item["item"], "company_bn": bank, "fed_bn": fed,
                     "company_minus_fed_bn": bank - fed})
    detail, total = rows[:-1], rows[-1]
    adjustment = {"item": "Line-to-total rounding"}
    for key in ("company_bn", "fed_bn", "company_minus_fed_bn"):
        adjustment[key] = total[key] - sum(r[key] for r in detail)
    return detail + [adjustment, total]


def build(output, threshold):
    from figures import plot_bridges, plot_frontier

    estimates = endpoints()
    company, fed = estimates["Company"], estimates["Fed"]
    # Validate the user-specified threshold before writing any exhibits.
    scenario(company, 0, 0, threshold)
    output.mkdir(exist_ok=True, parents=True)
    income = income_bridge()
    pre_tax = income[-1]["company_minus_fed_bn"]
    difference = company.capital - fed.capital
    residual = difference - pre_tax
    weight = 5000 * (1 / company.rwa + 1 / fed.rwa)
    numerator, denominator = attribute(company, fed)
    write_table(output / "income_bridge.csv", income)
    rows = [{"component": label, "contribution_bp": value} for label, value in [
        ("Reported pre-tax income difference", pre_tax * weight),
        ("Remaining capital difference", residual * weight),
        ("RWA difference", denominator),
        ("Total ending CET1 gap", numerator + denominator)]]
    write_table(output / "endpoint_bridge.csv", rows)
    low, high = capital_gap_bounds(company, fed)
    write_table(output / "capital_reconciliation.csv", [
        {"metric": key, "value_usd_bn": value} for key, value in [
            ("Company implied ending CET1", company.capital), ("Fed implied ending CET1", fed.capital),
            ("Company minus Fed", difference), ("Pre-tax income differential", pre_tax),
            ("Remaining difference", residual), ("Rounding lower bound on capital gap", low),
            ("Rounding upper bound on capital gap", high),
            # Fed PBT is displayed to 0.1bn and company PBT to 0.001bn.
            ("Rounding lower bound on remaining difference", low - pre_tax - .0505),
            ("Rounding upper bound on remaining difference", high - pre_tax + .0505)]])
    grid = []
    for name, endpoint in estimates.items():
        for growth in (-10, 0, 5, 10, 20):
            for loss in (0, .5, 1, 1.5, 2, 3):
                grid.append({"model": name, "threshold_pct": threshold, "rwa_change_pct": growth,
                             "net_loss_bn": loss, **scenario(endpoint, loss, growth, threshold)})
    write_table(output / "reverse_stress.csv", grid)
    start = float(read_table("endpoints.csv")[0]["start_pct"])
    changes = [(r["driver"], float(r["change_bp"])) for r in read_table("company_bridge.csv")]
    plot_bridges(output, start, company, fed, changes, numerator, denominator)
    plot_frontier(output, estimates, threshold)
    template = (ROOT / "templates" / "reverse_stress.html").read_text(encoding="utf-8")
    points = {name: {"rwa": e.rwa, "capital": e.capital} for name, e in estimates.items()}
    (output / "reverse_stress.html").write_text(
        template.replace("__ENDPOINTS__", json.dumps(points)), encoding="utf-8")
    print(f"Ending gap {numerator + denominator:.0f} bp | Capital {numerator:+.0f} bp | RWA {denominator:+.0f} bp")
    print(f"Capital difference ${difference:.3f}bn | Pre-tax ${pre_tax:.3f}bn | Unallocated ${residual:.3f}bn")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    exhibits = sub.add_parser("build", help="Generate charts and CSV exhibits")
    exhibits.add_argument("--out", type=Path, default=ROOT / "exhibits")
    exhibits.add_argument("--threshold", type=float, default=12, help="Hypothetical CET1 threshold in percent")
    shock = sub.add_parser("shock", help="Apply a shock to one published endpoint")
    shock.add_argument("--model", choices=["Company", "Fed"], default="Fed")
    shock.add_argument("--loss", type=float, default=0, help="Incremental after-tax CET1 loss, USD billions")
    shock.add_argument("--rwa-growth", type=float, default=0, help="Percent change from ending RWA")
    shock.add_argument("--threshold", type=float, default=12, help="Hypothetical CET1 threshold in percent")
    args = parser.parse_args()
    try:
        if args.command == "build":
            build(args.out, args.threshold)
        else:
            result = scenario(endpoints()[args.model], args.loss, args.rwa_growth, args.threshold)
            print(f"{args.model} endpoint | stressed CET1 {result['cet1_pct']:.2f}% | "
                  f"capital {result['cet1_bn']:.3f}bn | RWA {result['rwa_bn']:.3f}bn")
            print(f"Margin to {args.threshold:g}%: {result['margin_bp']:+.1f} bp "
                  f"({result['margin_bn']:+.3f}bn USD)")
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
