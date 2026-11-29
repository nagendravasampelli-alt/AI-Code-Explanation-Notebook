"""Menu-driven terminal interface."""
from .storage import load_records, save_records, ROOT
from .logic import *
from .services import export_all, create_charts, bulk_import

def ask(prompt, required=True):
    while True:
        value = input(prompt).strip()
        if value or not required: return value
        print("Please enter a value.")

def choose(prompt, options):
    while True:
        print(" / ".join(options))
        value = ask(prompt)
        if value in options: return value
        print("Choose one of the displayed options.")

def show(records):
    if not records: print("No matching records."); return
    print(f"\n{'ID':8} {'TITLE':24} {'CATEGORY':15} {'STATUS':12} {'PRIORITY':9}")
    print("-"*74)
    for r in records:
        print(f"{r['id']:8} {r['title'][:23]:24} {r['category'][:14]:15} {r['status']:12} {r['priority']:9}")

def run_cli():
    records = load_records()
    print("\n" + "="*58 + "\n  AI CODE EXPLANATION NOTEBOOK\n  Suggest · Check · Document · Learn\n" + "="*58)
    while True:
        print("\n1. Add notebook entry\n2. Browse / search records\n3. Add AI suggestion\n4. Check Python syntax\n5. Update status\n6. Executive summary & warnings\n7. Export reports & charts\n8. Bulk import CSV\n9. Save and exit")
        choice = ask("Select 1-9: ")
        try:
            if choice == "1":
                title = ask("Title: "); category = choose("Category: ", CATEGORIES)
                language = choose("Language: ", ["Python","Other"]); priority = choose("Priority: ", PRIORITIES)
                deadline = ask("Deadline YYYY-MM-DD (optional): ", False)
                code = ask("Original code (one line; optional): ", False)
                records.append(new_record(title,category,language,priority,deadline,code))
                save_records(records); print("Entry saved.")
            elif choice == "2":
                show(search_records(records, ask("Keyword (blank for all): ",False),
                                    choose("Category: ",["All"]+CATEGORIES), choose("Status: ",["All"]+STATUSES)))
            elif choice == "3":
                rid = ask("Record ID: ").upper()
                for i,r in enumerate(records):
                    if r["id"] == rid:
                        suggestion = ask("Paste suggestion from your approved AI assistant: ")
                        records[i] = update_record(r, suggestion=suggestion, status="Suggested")
                        save_records(records); print("Suggestion documented."); break
                else: print("Record not found.")
            elif choice == "4":
                code = []
                print("Paste Python code. Enter a line containing only END to finish.")
                while True:
                    line = input()
                    if line == "END": break
                    code.append(line)
                result = check_python("\n".join(code)); print(result["message"])
            elif choice == "5":
                rid = ask("Record ID: ").upper(); status = choose("New status: ", STATUSES)
                for i,r in enumerate(records):
                    if r["id"] == rid:
                        records[i] = update_record(r,status=status); save_records(records); print("Updated."); break
                else: print("Record not found.")
            elif choice == "6":
                s = summary(records)
                print(f"\nTotal: {s['total']} | Passed: {s['passed']} | Pass rate: {s['pass_rate']}%")
                for k,v in s["status_counts"].items(): print(f"{k:12}: {v}")
                for w in warnings(records): print("WARNING:",w)
            elif choice == "7":
                for p in export_all(records): print("Exported:",p)
                try:
                    for p in create_charts(records): print("Chart:",p)
                except RuntimeError as e: print(e)
            elif choice == "8":
                path = ask("CSV path: "); records,n,errors = bulk_import(path,records)
                print(f"Imported {n}; rejected/skipped {len(errors)}. See reports/bulk_import_errors.txt")
            elif choice == "9":
                save_records(records); print("Saved. Goodbye!"); return
            else: print("Enter a number from 1 to 9.")
        except (ValueError, OSError) as exc:
            print("Could not complete action:",exc)
