"""Exports, chart generation and CSV bulk import."""
from pathlib import Path
import csv
from .storage import ROOT, FIELDS, save_records, import_csv
from .logic import make_report, summary

def export_all(records):
    reports = ROOT / "reports"; reports.mkdir(exist_ok=True)
    md = reports / "executive_summary.md"
    txt = reports / "audit_log.txt"
    csv_path = reports / "summary_report.csv"
    report = make_report(records)
    md.write_text(report, encoding="utf-8")
    txt.write_text(report.replace("#", "").replace("*", ""), encoding="utf-8")
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader(); writer.writerows(records)
    return [md, txt, csv_path]

def create_charts(records):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise RuntimeError("Matplotlib is not installed. Run: pip install -r requirements.txt") from exc
    folder = ROOT / "charts"; folder.mkdir(exist_ok=True)
    s = summary(records)
    paths = []
    fig, ax = plt.subplots(figsize=(8, 4.5))
    labels = list(s["status_counts"]); values = list(s["status_counts"].values())
    ax.bar(labels, values); ax.set_title("Records by status"); ax.set_ylabel("Records")
    ax.tick_params(axis="x", rotation=25); fig.tight_layout()
    p = folder / "status_distribution.png"; fig.savefig(p, dpi=150); plt.close(fig); paths.append(p)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    labels = list(s["priority_counts"]); values = list(s["priority_counts"].values())
    ax.pie(values, labels=labels, autopct="%1.0f%%" if sum(values) else None, startangle=90)
    ax.set_title("Priority distribution"); fig.tight_layout()
    p = folder / "priority_distribution.png"; fig.savefig(p, dpi=150); plt.close(fig); paths.append(p)
    return paths

def bulk_import(path, records):
    imported, errors = import_csv(path)
    known = {r["id"] for r in records}
    accepted = []
    for r in imported:
        if r["id"] in known:
            errors.append(f"Duplicate ID {r['id']}: skipped")
        else:
            accepted.append(r); known.add(r["id"])
    merged = records + accepted
    save_records(merged)
    log = ROOT / "reports"; log.mkdir(exist_ok=True)
    (log / "bulk_import_errors.txt").write_text("\n".join(errors) if errors else "No row errors.", encoding="utf-8")
    return merged, len(accepted), errors
