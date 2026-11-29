"""Business rules, validation, code checks, search and reporting."""
from __future__ import annotations
import ast, io, re, uuid, statistics, subprocess, sys, tempfile, os
from datetime import datetime, date
from pathlib import Path
from .storage import FIELDS

STATUSES = ["Draft", "Suggested", "Testing", "Passed", "Needs work", "Archived"]
CATEGORIES = ["Learning", "Bug fix", "Refactoring", "Performance", "Readability", "Other"]
PRIORITIES = ["Low", "Medium", "High", "Critical"]

def now():
    return datetime.now().isoformat(timespec="minutes")

def new_record(title, category, language, priority, deadline="", original_code="", notes=""):
    title = clean_text(title, "Title", 80)
    if category not in CATEGORIES: raise ValueError("Choose a valid category")
    if language not in {"Python", "Other"}: raise ValueError("Choose Python or Other")
    if priority not in PRIORITIES: raise ValueError("Choose a valid priority")
    if deadline:
        try: date.fromisoformat(deadline)
        except ValueError: raise ValueError("Deadline must use YYYY-MM-DD")
    stamp = now()
    return {"id": uuid.uuid4().hex[:8].upper(), "title": title, "category": category,
            "language": language, "status": "Draft", "priority": priority,
            "created_at": stamp, "updated_at": stamp, "deadline": deadline,
            "original_code": original_code, "suggestion": "", "test_result": "Not tested", "notes": notes}

def clean_text(value, label, max_len=500):
    value = str(value or "").strip()
    if not value: raise ValueError(f"{label} cannot be blank")
    if len(value) > max_len: raise ValueError(f"{label} must be {max_len} characters or fewer")
    return value

def update_record(record, **changes):
    allowed = {"status", "suggestion", "test_result", "notes", "deadline", "priority"}
    if set(changes) - allowed: raise ValueError("Unsupported field update")
    updated = dict(record)
    updated.update({k: str(v) for k, v in changes.items()})
    updated["updated_at"] = now()
    from .storage import validate_record
    return validate_record(updated)

def check_python(code):
    """Static syntax/AST checks. Does not execute submitted code."""
    if not str(code).strip(): return {"ok": False, "message": "Code is empty.", "lines": 0, "functions": 0}
    try:
        tree = ast.parse(code)
        compile(tree, "<notebook-snippet>", "exec")
        functions = sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) for n in ast.walk(tree))
        imports = [n for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom))]
        risky = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                 and n.func.id in {"eval", "exec", "compile", "__import__"}]
        notes = [f"{len(imports)} import statement(s)", f"{functions} function(s)"]
        if risky: notes.append("Review dynamic execution calls carefully")
        return {"ok": True, "message": "Syntax check passed. " + " · ".join(notes),
                "lines": len(code.splitlines()), "functions": functions, "warnings": len(risky)}
    except (SyntaxError, ValueError, TypeError) as exc:
        return {"ok": False, "message": f"{type(exc).__name__}: {exc}", "lines": len(code.splitlines()), "functions": 0}

def search_records(records, keyword="", category="All", status="All"):
    key = keyword.casefold().strip()
    out = []
    for r in records:
        haystack = " ".join(str(r.get(k, "")) for k in ("title","category","language","status","priority","notes","suggestion"))
        if key and key not in haystack.casefold(): continue
        if category != "All" and r["category"] != category: continue
        if status != "All" and r["status"] != status: continue
        out.append(r)
    return out

def summary(records):
    total = len(records)
    counts = {s: sum(r["status"] == s for r in records) for s in STATUSES}
    priorities = {p: sum(r["priority"] == p for r in records) for p in PRIORITIES}
    dated = [r for r in records if r.get("deadline")]
    overdue = [r for r in dated if r["deadline"] < date.today().isoformat() and r["status"] not in {"Passed","Archived"}]
    passed = counts["Passed"]
    return {"total": total, "passed": passed, "pass_rate": round(passed/total*100, 1) if total else 0,
            "status_counts": counts, "priority_counts": priorities, "overdue": overdue,
            "average_code_lines": round(statistics.mean([len(r.get("original_code","").splitlines()) for r in records]), 1) if records else 0}

def warnings(records):
    result = []
    today = date.today().isoformat()
    for r in records:
        if r.get("deadline") and r["deadline"] < today and r["status"] not in {"Passed","Archived"}:
            result.append(f"OVERDUE · {r['id']} · {r['title']} ({r['deadline']})")
        if r["priority"] == "Critical" and r["status"] not in {"Passed","Archived"}:
            result.append(f"CRITICAL · {r['id']} · {r['title']} is still {r['status']}")
    return result

def make_report(records):
    s = summary(records)
    lines = ["# AI Code Explanation Notebook — Executive Summary", "",
             f"Generated: {now()}", "", "## Overview",
             f"- Total records: {s['total']}", f"- Passed: {s['passed']}",
             f"- Pass rate: {s['pass_rate']}%", f"- Average original-code length: {s['average_code_lines']} lines",
             "", "## Status breakdown"]
    lines += [f"- {k}: {v}" for k,v in s["status_counts"].items()]
    lines += ["", "## Priority breakdown"] + [f"- {k}: {v}" for k,v in s["priority_counts"].items()]
    lines += ["", "## Attention required"]
    lines += [f"- {w}" for w in warnings(records)] or ["- No active warnings."]
    lines += ["", "## Record details"]
    for r in records:
        lines += [f"### {r['id']} — {r['title']}", f"- Category: {r['category']} | Priority: {r['priority']} | Status: {r['status']}",
                  f"- Language: {r['language']} | Deadline: {r['deadline'] or 'Not set'}",
                  f"- Test result: {r['test_result']}", f"- Notes: {r['notes'] or '—'}", ""]
    return "\n".join(lines)
