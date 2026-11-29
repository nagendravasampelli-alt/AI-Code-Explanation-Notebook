# AI Code Explanation Notebook

A beginner-friendly local workspace for recording Python improvement tasks, documenting suggestions from an approved AI assistant, checking Python syntax, tracking outcomes, searching records, and exporting analytics.

## Features

- Modern Tkinter desktop interface **and** menu-driven terminal interface.
- Defensive validation for required fields, categories, priorities, statuses, and ISO dates.
- Python syntax/AST validation without executing pasted code.
- Local JSON persistence plus synchronized CSV storage; malformed JSON is backed up and reset safely.
- Keyword, category, and status filtering.
- Executive metrics, overdue/critical warnings, status and priority charts.
- Markdown, text audit log, and CSV report exports.
- Bulk CSV import with duplicate detection and row-by-row error log.
- 40 sample records in both `data/records.json` and `data/records.csv`.

## Requirements

- Python 3.10+
- Tkinter (usually included with standard Python on Windows)
- Matplotlib for charts (`pip install -r requirements.txt`)

## Run on Windows / VS Code

1. Extract the ZIP and open the `ai_code_explanation_notebook` folder in VS Code.
2. Open **Terminal → New Terminal**.
3. Create a virtual environment:

   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use `.\.venv\Scripts\python.exe` in place of `python` below.
4. Install the chart dependency:

   ```powershell
   python -m pip install -r requirements.txt
   ```
5. Launch the desktop app:

   ```powershell
   python app.py
   ```

   Launch the terminal menu instead:

   ```powershell
   python app.py --cli
   ```

## AI assistant workflow

The project intentionally does not assume a vendor, API key, or unapproved external service. Open your institution-approved AI assistant separately, ask it to explain or improve the recorded Python snippet, then paste its proposed changes into the **AI assistant suggestion** field. Use **Check Python syntax** to parse and compile-check the suggestion, review the result yourself, and update the record status. Syntax validation is not a proof of correctness and does not run the program.

**Safety:** Do not paste secrets, passwords, API keys, or private data. Only review code you trust. The checker parses code but does not execute it.

## Data files

- `data/records.json`: primary structured store.
- `data/records.csv`: synchronized spreadsheet-friendly copy.
- `reports/`: generated Markdown, text, CSV, and import-error reports.
- `charts/`: generated PNG charts.

The app creates missing data files automatically. If JSON is corrupted, it preserves a `.corrupt.json` backup and starts with an empty dataset.

## CSV import format

The CSV header must contain these columns:

`id,title,category,language,status,priority,created_at,updated_at,deadline,original_code,suggestion,test_result,notes`

Every row is validated. Duplicate IDs are skipped. Row-level errors are written to `reports/bulk_import_errors.txt`.

## Tests

Run:

```powershell
python -m unittest discover -s tests -v
```
