"""Tkinter desktop interface with a clean modern layout."""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from .storage import load_records, save_records, ROOT
from .logic import *
from .services import export_all, create_charts, bulk_import

BG = "#F4F7FB"; NAVY = "#17243A"; BLUE = "#4169E1"; MUTED = "#68758A"
class NotebookGUI:
    def __init__(self, root):
        self.root=root; self.root.title("AI Code Explanation Notebook"); self.root.geometry("1180x760"); self.root.minsize(950,650)
        self.records=load_records()
        self.style=ttk.Style(); self.style.theme_use("clam")
        self.style.configure("Treeview", rowheight=34, font=("Segoe UI",10), background="white", fieldbackground="white")
        self.style.configure("Treeview.Heading", font=("Segoe UI",9,"bold"), background="#E9EEF7", foreground=NAVY)
        self.style.configure("TCombobox", padding=7)
        self.build(); self.refresh()
    def build(self):
        self.root.configure(bg=BG)
        shell=tk.Frame(self.root,bg=BG); shell.pack(fill="both",expand=True)
        side=tk.Frame(shell,bg=NAVY,width=220); side.pack(side="left",fill="y"); side.pack_propagate(False)
        tk.Label(side,text="◈  CODE NOTEBOOK",bg=NAVY,fg="white",font=("Segoe UI",15,"bold")).pack(anchor="w",padx=22,pady=(28,4))
        tk.Label(side,text="AI-assisted improvement workspace",bg=NAVY,fg="#AAB8D0",font=("Segoe UI",9),wraplength=175).pack(anchor="w",padx=22,pady=(0,28))
        for label,cmd in [("Dashboard",self.refresh),("New entry",self.add_dialog),("Search records",self.search_dialog),("Import CSV",self.import_file),("Export reports",self.export),("Generate charts",self.charts),("Terminal mode",self.terminal_hint)]:
            tk.Button(side,text=label,command=cmd,anchor="w",bg=NAVY,fg="white",activebackground="#2B3B57",activeforeground="white",relief="flat",font=("Segoe UI",10),padx=20,pady=12).pack(fill="x")
        main=tk.Frame(shell,bg=BG); main.pack(side="left",fill="both",expand=True,padx=30,pady=26)
        top=tk.Frame(main,bg=BG); top.pack(fill="x")
        tk.Label(top,text="Workspace overview",bg=BG,fg=NAVY,font=("Segoe UI",23,"bold")).pack(side="left")
        tk.Button(top,text="+  New notebook entry",command=self.add_dialog,bg=BLUE,fg="white",relief="flat",font=("Segoe UI",10,"bold"),padx=16,pady=10).pack(side="right")
        self.cards=tk.Frame(main,bg=BG); self.cards.pack(fill="x",pady=22)
        self.card_labels={}
        for key,label in [("total","Total records"),("passed","Passed checks"),("pass_rate","Pass rate"),("overdue","Overdue")]:
            card=tk.Frame(self.cards,bg="white",highlightbackground="#E3E9F2",highlightthickness=1); card.pack(side="left",fill="x",expand=True,padx=(0,12))
            tk.Label(card,text=label,bg="white",fg=MUTED,font=("Segoe UI",9)).pack(anchor="w",padx=16,pady=(14,2))
            val=tk.Label(card,text="0",bg="white",fg=NAVY,font=("Segoe UI",21,"bold")); val.pack(anchor="w",padx=16,pady=(0,14)); self.card_labels[key]=val
        bar=tk.Frame(main,bg=BG); bar.pack(fill="x",pady=(4,10))
        tk.Label(bar,text="Recent notebook records",bg=BG,fg=NAVY,font=("Segoe UI",14,"bold")).pack(side="left")
        tk.Button(bar,text="Search / filter",command=self.search_dialog,bg="#E7EDFA",fg=BLUE,relief="flat",padx=12,pady=7).pack(side="right")
        cols=("id","title","category","status","priority","deadline")
        self.tree=ttk.Treeview(main,columns=cols,show="headings",height=11)
        for c,w in zip(cols,(90,260,140,115,95,110)):
            self.tree.heading(c,text=c.replace("_"," ").title()); self.tree.column(c,width=w,anchor="w")
        self.tree.pack(fill="both",expand=True)
        self.tree.bind("<Double-1>",self.open_selected)
        self.warning=tk.Label(main,text="",bg=BG,fg="#B45309",font=("Segoe UI",9),anchor="w"); self.warning.pack(fill="x",pady=12)
        tk.Label(main,text="Tip: double-click a record to add an AI suggestion, run a syntax check, or update its status.",bg=BG,fg=MUTED,font=("Segoe UI",9)).pack(anchor="w")
    def refresh(self, rows=None):
        self.records=load_records(); s=summary(self.records)
        vals={"total":s["total"],"passed":s["passed"],"pass_rate":f"{s['pass_rate']}%","overdue":len(s["overdue"])}
        for k,v in vals.items(): self.card_labels[k].config(text=str(v))
        for item in self.tree.get_children(): self.tree.delete(item)
        for r in (rows if rows is not None else self.records[-100:][::-1]):
            self.tree.insert("", "end", values=tuple(r[k] for k in ("id","title","category","status","priority","deadline")))
        ws=warnings(self.records)
        self.warning.config(text=("  ⚠  "+"   |   ".join(ws[:3])) if ws else "✓  No overdue or critical items")
    def add_dialog(self):
        win=tk.Toplevel(self.root); win.title("New notebook entry"); win.geometry("560x620"); win.configure(bg=BG); win.transient(self.root)
        fields={}
        def field(label,kind="entry",values=None):
            tk.Label(win,text=label,bg=BG,fg=NAVY,font=("Segoe UI",9,"bold")).pack(anchor="w",padx=24,pady=(12,4))
            if kind=="combo":
                w=ttk.Combobox(win,values=values,state="readonly"); w.current(0)
            else: w=tk.Entry(win,font=("Segoe UI",10),relief="solid",bd=1)
            w.pack(fill="x",padx=24,ipady=7); fields[label]=w
        field("Title"); field("Category","combo",CATEGORIES); field("Language","combo",["Python","Other"]); field("Priority","combo",PRIORITIES); field("Deadline (YYYY-MM-DD, optional)")
        tk.Label(win,text="Original code (optional)",bg=BG,fg=NAVY,font=("Segoe UI",9,"bold")).pack(anchor="w",padx=24,pady=(12,4))
        code=tk.Text(win,height=7,font=("Consolas",10)); code.pack(fill="both",padx=24)
        def save():
            try:
                r=new_record(fields["Title"].get(),fields["Category"].get(),fields["Language"].get(),fields["Priority"].get(),fields["Deadline (YYYY-MM-DD, optional)"].get(),code.get("1.0","end-1c"))
                self.records.append(r); save_records(self.records); win.destroy(); self.refresh()
            except ValueError as e: messagebox.showerror("Check your input",str(e),parent=win)
        tk.Button(win,text="Save notebook entry",command=save,bg=BLUE,fg="white",relief="flat",padx=18,pady=10).pack(pady=18)
    def selected(self):
        sel=self.tree.selection()
        if not sel: return None
        rid=self.tree.item(sel[0],"values")[0]
        return next((i for i,r in enumerate(self.records) if r["id"]==rid),None)
    def open_selected(self,event=None):
        idx=self.selected()
        if idx is None: return
        r=self.records[idx]; win=tk.Toplevel(self.root); win.title(f"{r['id']} — {r['title']}"); win.geometry("760x720"); win.configure(bg=BG)
        tk.Label(win,text=r["title"],bg=BG,fg=NAVY,font=("Segoe UI",18,"bold")).pack(anchor="w",padx=20,pady=(18,4))
        tk.Label(win,text=f"{r['id']}  ·  {r['category']}  ·  {r['priority']}  ·  {r['status']}",bg=BG,fg=MUTED).pack(anchor="w",padx=20)
        tk.Label(win,text="Original code",bg=BG,fg=NAVY,font=("Segoe UI",10,"bold")).pack(anchor="w",padx=20,pady=(16,4))
        original=tk.Text(win,height=8,font=("Consolas",10)); original.pack(fill="x",padx=20); original.insert("1.0",r["original_code"])
        tk.Label(win,text="AI assistant suggestion (paste a suggestion from your approved assistant)",bg=BG,fg=NAVY,font=("Segoe UI",10,"bold")).pack(anchor="w",padx=20,pady=(12,4))
        suggestion=tk.Text(win,height=8,font=("Consolas",10)); suggestion.pack(fill="x",padx=20); suggestion.insert("1.0",r["suggestion"])
        result=tk.Label(win,text=r["test_result"],bg=BG,fg=MUTED,wraplength=700); result.pack(anchor="w",padx=20,pady=8)
        status=ttk.Combobox(win,values=STATUSES,state="readonly"); status.set(r["status"]); status.pack(anchor="w",padx=20,pady=5)
        def syntax():
            res=check_python(suggestion.get("1.0","end-1c") or original.get("1.0","end-1c"))
            result.config(text=res["message"],fg="#16804A" if res["ok"] else "#B42318")
        def save():
            try:
                self.records[idx]=update_record(self.records[idx],suggestion=suggestion.get("1.0","end-1c"),status=status.get(),test_result=result.cget("text"))
                save_records(self.records); self.refresh(); win.destroy()
            except ValueError as e: messagebox.showerror("Validation",str(e),parent=win)
        actions=tk.Frame(win,bg=BG); actions.pack(pady=12)
        tk.Button(actions,text="Check Python syntax",command=syntax,bg="#E7EDFA",fg=BLUE,relief="flat",padx=12,pady=9).pack(side="left",padx=5)
        tk.Button(actions,text="Save changes",command=save,bg=BLUE,fg="white",relief="flat",padx=18,pady=9).pack(side="left",padx=5)
    def search_dialog(self):
        win=tk.Toplevel(self.root); win.title("Search records"); win.geometry("430x280"); win.configure(bg=BG)
        tk.Label(win,text="Keyword",bg=BG,fg=NAVY).pack(anchor="w",padx=20,pady=(18,4)); key=tk.Entry(win); key.pack(fill="x",padx=20,ipady=6)
        cat=ttk.Combobox(win,values=["All"]+CATEGORIES,state="readonly"); cat.set("All"); cat.pack(fill="x",padx=20,pady=10)
        st=ttk.Combobox(win,values=["All"]+STATUSES,state="readonly"); st.set("All"); st.pack(fill="x",padx=20,pady=5)
        def go():
            self.refresh(search_records(self.records,key.get(),cat.get(),st.get())); win.destroy()
        tk.Button(win,text="Apply filters",command=go,bg=BLUE,fg="white",relief="flat",padx=16,pady=9).pack(pady=15)
    def import_file(self):
        path=filedialog.askopenfilename(filetypes=[("CSV files","*.csv")])
        if not path:return
        try:
            self.records,n,errors=bulk_import(path,self.records); self.refresh()
            messagebox.showinfo("Import complete",f"Imported {n} record(s).\nRejected/skipped: {len(errors)}\nDetails: reports/bulk_import_errors.txt")
        except Exception as e: messagebox.showerror("Import failed",str(e))
    def export(self):
        try:
            paths=export_all(self.records); messagebox.showinfo("Reports exported","\n".join(str(p.relative_to(ROOT)) for p in paths))
        except Exception as e: messagebox.showerror("Export failed",str(e))
    def charts(self):
        try:
            paths=create_charts(self.records); messagebox.showinfo("Charts generated","\n".join(str(p.relative_to(ROOT)) for p in paths))
        except Exception as e: messagebox.showerror("Chart error",str(e))
    def terminal_hint(self):
        messagebox.showinfo("Terminal mode","Open a terminal in this project folder and run:\npython app.py --cli")
def run_gui():
    root=tk.Tk(); NotebookGUI(root); root.mainloop()
