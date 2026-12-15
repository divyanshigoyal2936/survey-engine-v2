"""
Synthetic Survey Engine - Graphical User Interface (UI)
Run this file: python ui.py
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading

# Import core modules
from module1 import OCCUPATIONS, INTERESTS, BUDGETS, generate_persona
from module3 import UserMemory
from module5 import build_full_persona, generate_answer
from module6 import test_features
from module7 import run_journey, funnel_report
from module10 import create_experiment, load_experiments, build_report, save_report, get_experiment


class SurveyEngineUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Synthetic Survey Engine - PM Research Studio")
        self.root.geometry("1100x750")
        self.root.minsize(950, 650)

        # Initialize State
        self.memory = UserMemory()
        self.current_user = build_full_persona()

        # Apply Modern TTK Styles
        self._setup_styles()

        # Build Main Layout: Left Sidebar (Persona) + Right Content (Tabs)
        self._build_layout()

        # Populate Initial Persona
        self.refresh_persona_display()

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')

        # Colors
        self.bg_color = "#f4f6f9"
        self.card_bg = "#ffffff"
        self.primary = "#2563eb"
        self.text_dark = "#1e293b"
        self.text_muted = "#64748b"

        self.root.configure(bg=self.bg_color)

        style.configure("TFrame", background=self.bg_color)
        style.configure("Card.TFrame", background=self.card_bg, relief="flat")
        style.configure("TLabel", background=self.bg_color, foreground=self.text_dark, font=("Segoe UI", 10))
        style.configure("CardTitle.TLabel", background=self.card_bg, foreground=self.text_dark, font=("Segoe UI", 12, "bold"))
        style.configure("Muted.TLabel", background=self.card_bg, foreground=self.text_muted, font=("Segoe UI", 9))
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"), background=self.primary, foreground="white")
        style.map("Accent.TButton", background=[("active", "#1d4ed8")])
        
        style.configure("TNotebook", background=self.bg_color)
        style.configure("TNotebook.Tab", font=("Segoe UI", 10, "bold"), padding=[12, 8])

    def _build_layout(self):
        # Master container
        main_pane = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_pane.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

        # ----------------- LEFT SIDEBAR: ACTIVE PERSONA -----------------
        sidebar = ttk.Frame(main_pane, style="Card.TFrame", width=320)
        main_pane.add(sidebar, weight=1)

        # Header
        ttk.Label(sidebar, text="Active Synthetic Persona", style="CardTitle.TLabel").pack(anchor="w", padx=15, pady=(15, 4))
        ttk.Label(sidebar, text="Current respondent profile", style="Muted.TLabel").pack(anchor="w", padx=15, pady=(0, 10))

        # Persona Details Card
        self.persona_card = tk.Text(sidebar, height=14, wrap=tk.WORD, font=("Consolas", 10), bg="#f8fafc", fg=self.text_dark, relief="flat", padx=10, pady=10)
        self.persona_card.pack(fill=tk.X, padx=15, pady=5)
        self.persona_card.config(state=tk.DISABLED)

        # Action Buttons
        btn_frame = ttk.Frame(sidebar, style="Card.TFrame")
        btn_frame.pack(fill=tk.X, padx=15, pady=12)

        ttk.Button(btn_frame, text="🎲 Random Persona", style="Accent.TButton", command=self.action_random_persona).pack(fill=tk.X, pady=4)
        ttk.Button(btn_frame, text="✏️ Custom Persona", command=self.open_custom_persona_dialog).pack(fill=tk.X, pady=4)

        # Quick stats / status
        self.lbl_status = ttk.Label(sidebar, text="Ready", style="Muted.TLabel")
        self.lbl_status.pack(side=tk.BOTTOM, anchor="w", padx=15, pady=10)

        # ----------------- RIGHT PANEL: FUNCTION TABS -----------------
        content_frame = ttk.Frame(main_pane)
        main_pane.add(content_frame, weight=3)

        self.notebook = ttk.Notebook(content_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Tab 1: Synthetic Interview (Q&A)
        self.tab_interview = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_interview, text="💬 Interview")
        self._init_interview_tab()

        # Tab 2: Feature Testing
        self.tab_features = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_features, text="⭐ Feature Test")
        self._init_features_tab()

        # Tab 3: Customer Journey & Funnel
        self.tab_journey = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_journey, text="🛒 User Journey")
        self._init_journey_tab()

        # Tab 4: Memory & Audit
        self.tab_memory = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_memory, text="🧠 Memory")
        self._init_memory_tab()

        # Tab 5: Experiments & Analytics
        self.tab_experiments = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_experiments, text="📊 Experiments")
        self._init_experiments_tab()

    # ================= TAB 1: INTERVIEW =================
    def _init_interview_tab(self):
        f = ttk.Frame(self.tab_interview, padding=12)
        f.pack(fill=tk.BOTH, expand=True)

        ttk.Label(f, text="Ask questions to test persona's behavioral responses", style="Muted.TLabel").pack(anchor="w", pady=(0, 8))

        # Chat display area
        self.chat_display = scrolledtext.ScrolledText(f, wrap=tk.WORD, font=("Segoe UI", 10), bg="#ffffff", relief="solid", bd=1)
        self.chat_display.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        self.chat_display.tag_config("pm", foreground="#2563eb", font=("Segoe UI", 10, "bold"))
        self.chat_display.tag_config("persona", foreground="#0f172a")
        self.chat_display.config(state=tk.DISABLED)

        # Input row
        inp_row = ttk.Frame(f)
        inp_row.pack(fill=tk.X)

        self.entry_question = ttk.Entry(inp_row, font=("Segoe UI", 11))
        self.entry_question.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        self.entry_question.bind("<Return>", lambda e: self.action_ask_question())

        ttk.Button(inp_row, text="Send Question", style="Accent.TButton", command=self.action_ask_question).pack(side=tk.RIGHT)

    def action_ask_question(self):
        q = self.entry_question.get().strip()
        if not q:
            return
        self.entry_question.delete(0, tk.END)

        answer = generate_answer(q, self.current_user)
        self.memory.add_memory(q, answer)

        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, f"PM: {q}\n", "pm")
        self.chat_display.insert(tk.END, f"Persona ({self.current_user['name']}): {answer}\n\n", "persona")
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)

        self.refresh_memory_display()

    # ================= TAB 2: FEATURES =================
    def _init_features_tab(self):
        f = ttk.Frame(self.tab_features, padding=15)
        f.pack(fill=tk.BOTH, expand=True)

        header_row = ttk.Frame(f)
        header_row.pack(fill=tk.X, pady=(0, 12))
        ttk.Label(header_row, text="Evaluate product feature acceptance for active persona", style="CardTitle.TLabel").pack(side=tk.LEFT)
        ttk.Button(header_row, text="⚡ Run Feature Benchmark", style="Accent.TButton", command=self.action_rate_features).pack(side=tk.RIGHT)

        # Table of features
        cols = ("Feature", "Rating", "Score Bar")
        self.tree_features = ttk.Treeview(f, columns=cols, show="headings", height=8)
        self.tree_features.heading("Feature", text="Product Feature")
        self.tree_features.heading("Rating", text="Rating (1-5)")
        self.tree_features.heading("Score Bar", text="Acceptance Level")
        self.tree_features.column("Feature", width=250)
        self.tree_features.column("Rating", width=100, anchor="center")
        self.tree_features.column("Score Bar", width=300)
        self.tree_features.pack(fill=tk.BOTH, expand=True)

        self.action_rate_features()

    def action_rate_features(self):
        for row in self.tree_features.get_children():
            self.tree_features.delete(row)
        results = test_features(self.current_user)
        for r in results:
            score = r['rating']
            bar = "★" * score + "☆" * (5 - score) + f"  ({score}/5)"
            self.tree_features.insert("", tk.END, values=(r['feature'], f"{score}/5", bar))

    # ================= TAB 3: USER JOURNEY =================
    def _init_journey_tab(self):
        f = ttk.Frame(self.tab_journey, padding=15)
        f.pack(fill=tk.BOTH, expand=True)

        btn_row = ttk.Frame(f)
        btn_row.pack(fill=tk.X, pady=(0, 12))

        ttk.Button(btn_row, text="▶ Simulate Single Journey", style="Accent.TButton", command=self.action_run_journey).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(btn_row, text="📊 Run Funnel Analytics (200 Users)", command=self.action_run_funnel).pack(side=tk.LEFT)

        self.journey_output = scrolledtext.ScrolledText(f, font=("Consolas", 10), bg="#ffffff", wrap=tk.WORD)
        self.journey_output.pack(fill=tk.BOTH, expand=True)

    def action_run_journey(self):
        result = run_journey(self.current_user)
        self.journey_output.delete("1.0", tk.END)
        self.journey_output.insert(tk.END, f"=== Customer Journey for {self.current_user['name']} ===\n")
        self.journey_output.insert(tk.END, f"Behavior: {self.current_user.get('behavior')} | Budget: {self.current_user.get('budget')}\n\n")

        for idx, entry in enumerate(result['log'], start=1):
            self.journey_output.insert(tk.END, f"  {idx}. {entry['step']:<22} {entry['seconds']:>3}s  {entry['status']}\n")

        if result['completed']:
            self.journey_output.insert(tk.END, f"\n[SUCCESS] PURCHASE COMPLETED in {result['total_seconds']}s\n")
        else:
            self.journey_output.insert(tk.END, f"\n[ABANDONED] Customer left at '{result['dropped_at']}' after {result['total_seconds']}s\n")

    def action_run_funnel(self):
        self.journey_output.delete("1.0", tk.END)
        self.journey_output.insert(tk.END, "Running simulation over 200 synthetic users...\n")
        
        def task():
            # capture console or build direct summary
            import io, sys
            buffer = io.StringIO()
            old_stdout = sys.stdout
            try:
                sys.stdout = buffer
                funnel_report(200)
            finally:
                sys.stdout = old_stdout
            out = buffer.getvalue()
            self.root.after(0, lambda: self.journey_output.insert(tk.END, f"\n{out}"))

        threading.Thread(target=task, daemon=True).start()

    # ================= TAB 4: MEMORY =================
    def _init_memory_tab(self):
        f = ttk.Frame(self.tab_memory, padding=15)
        f.pack(fill=tk.BOTH, expand=True)

        ctrl_row = ttk.Frame(f)
        ctrl_row.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(ctrl_row, text="Search Memory:").pack(side=tk.LEFT, padx=(0, 6))
        self.entry_mem_search = ttk.Entry(ctrl_row, width=25)
        self.entry_mem_search.pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(ctrl_row, text="Search", command=self.action_search_memory).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(ctrl_row, text="Show All", command=self.refresh_memory_display).pack(side=tk.LEFT, padx=(0, 12))
        ttk.Button(ctrl_row, text="🗑️ Clear Memory", command=self.action_clear_memory).pack(side=tk.RIGHT)

        self.memory_display = scrolledtext.ScrolledText(f, font=("Segoe UI", 10), bg="#ffffff", wrap=tk.WORD)
        self.memory_display.pack(fill=tk.BOTH, expand=True)

        self.refresh_memory_display()

    def refresh_memory_display(self):
        self.memory_display.delete("1.0", tk.END)
        items = self.memory.show_memory()
        if not items:
            self.memory_display.insert(tk.END, "No questions in memory yet.")
            return
        for i, item in enumerate(items, 1):
            self.memory_display.insert(tk.END, f"[{i}] Question: {item['question']}\n    Answer:   {item['answer']}\n\n")

    def action_search_memory(self):
        word = self.entry_mem_search.get().strip()
        if not word:
            self.refresh_memory_display()
            return
        results = self.memory.search_memory(word)
        self.memory_display.delete("1.0", tk.END)
        self.memory_display.insert(tk.END, f"=== Search Results for '{word}' ({len(results)} found) ===\n\n")
        for i, item in enumerate(results, 1):
            self.memory_display.insert(tk.END, f"[{i}] Question: {item['question']}\n    Answer:   {item['answer']}\n\n")

    def action_clear_memory(self):
        if messagebox.askyesno("Confirm Clear", "Are you sure you want to clear all stored interview memory?"):
            self.memory.clear()
            self.refresh_memory_display()

    # ================= TAB 5: EXPERIMENTS =================
    def _init_experiments_tab(self):
        f = ttk.Frame(self.tab_experiments, padding=15)
        f.pack(fill=tk.BOTH, expand=True)

        top_row = ttk.Frame(f)
        top_row.pack(fill=tk.X, pady=(0, 10))

        ttk.Button(top_row, text="➕ Run New Experiment (50 Users)", style="Accent.TButton", command=self.action_new_experiment).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(top_row, text="🔄 Refresh Experiments List", command=self.action_load_experiments).pack(side=tk.LEFT)

        # Paned view: experiment list left, report viewer right
        exp_panes = ttk.PanedWindow(f, orient=tk.HORIZONTAL)
        exp_panes.pack(fill=tk.BOTH, expand=True)

        # Left list
        self.tree_exp = ttk.Treeview(exp_panes, columns=("ID", "Product", "Date"), show="headings", height=8)
        self.tree_exp.heading("ID", text="ID")
        self.tree_exp.heading("Product", text="Product")
        self.tree_exp.heading("Date", text="Date")
        self.tree_exp.column("ID", width=60, anchor="center")
        self.tree_exp.column("Product", width=160)
        self.tree_exp.column("Date", width=120)
        self.tree_exp.bind("<<TreeviewSelect>>", self.on_select_experiment)
        exp_panes.add(self.tree_exp, weight=1)

        # Right report viewer
        self.exp_report_view = scrolledtext.ScrolledText(exp_panes, font=("Consolas", 10), bg="#ffffff", wrap=tk.WORD)
        exp_panes.add(self.exp_report_view, weight=2)

        self.action_load_experiments()

    def action_new_experiment(self):
        exp = create_experiment("Online Shopping App", 50)
        save_report(exp)
        self.action_load_experiments()
        self.exp_report_view.delete("1.0", tk.END)
        self.exp_report_view.insert(tk.END, build_report(exp))

    def action_load_experiments(self):
        for r in self.tree_exp.get_children():
            self.tree_exp.delete(r)
        experiments = load_experiments()
        for e in experiments:
            self.tree_exp.insert("", tk.END, values=(e.get('experiment_id'), e.get('product'), e.get('date')))

    def on_select_experiment(self, event):
        sel = self.tree_exp.selection()
        if not sel:
            return
        item = self.tree_exp.item(sel[0])
        exp_id = item['values'][0]
        exp = get_experiment(int(exp_id))
        if exp:
            self.exp_report_view.delete("1.0", tk.END)
            self.exp_report_view.insert(tk.END, build_report(exp))

    # ================= PERSONA MANAGEMENT =================
    def action_random_persona(self):
        self.current_user = build_full_persona()
        self.refresh_persona_display()
        self.action_rate_features()
        self.lbl_status.config(text="Generated new random persona.")

    def refresh_persona_display(self):
        self.persona_card.config(state=tk.NORMAL)
        self.persona_card.delete("1.0", tk.END)

        p = self.current_user
        lines = [
            f"Name:        {p.get('name')}",
            f"Age:         {p.get('age')}",
            f"Occupation:  {p.get('occupation')}",
            f"Interests:   {p.get('interests')}",
            f"Budget:      {p.get('budget')}",
            f"Behavior:    {p.get('behavior')}",
            "",
            "Psychology Traits:"
        ]
        for k, v in p.get('psychology', {}).items():
            lines.append(f"  • {k:<19} : {v}")

        self.persona_card.insert(tk.END, "\n".join(lines))
        self.persona_card.config(state=tk.DISABLED)

    def open_custom_persona_dialog(self):
        dlg = tk.Toplevel(self.root)
        dlg.title("Configure Custom Persona")
        dlg.geometry("400x380")
        dlg.resizable(False, False)
        dlg.transient(self.root)
        dlg.grab_set()

        f = ttk.Frame(dlg, padding=20)
        f.pack(fill=tk.BOTH, expand=True)

        ttk.Label(f, text="Name:").grid(row=0, column=0, sticky="w", pady=6)
        entry_name = ttk.Entry(f, width=25)
        entry_name.insert(0, "Custom_User")
        entry_name.grid(row=0, column=1, pady=6)

        ttk.Label(f, text="Age (18-60):").grid(row=1, column=0, sticky="w", pady=6)
        entry_age = ttk.Entry(f, width=25)
        entry_age.insert(0, "28")
        entry_age.grid(row=1, column=1, pady=6)

        ttk.Label(f, text="Occupation:").grid(row=2, column=0, sticky="w", pady=6)
        combo_occ = ttk.Combobox(f, values=OCCUPATIONS, state="readonly", width=23)
        combo_occ.set(OCCUPATIONS[0])
        combo_occ.grid(row=2, column=1, pady=6)

        ttk.Label(f, text="Interest:").grid(row=3, column=0, sticky="w", pady=6)
        combo_int = ttk.Combobox(f, values=INTERESTS, state="readonly", width=23)
        combo_int.set(INTERESTS[0])
        combo_int.grid(row=3, column=1, pady=6)

        ttk.Label(f, text="Budget:").grid(row=4, column=0, sticky="w", pady=6)
        combo_bud = ttk.Combobox(f, values=BUDGETS, state="readonly", width=23)
        combo_bud.set("medium")
        combo_bud.grid(row=4, column=1, pady=6)

        def save():
            age_val = int(entry_age.get()) if entry_age.get().isdigit() else 25
            custom_data = {
                'name': entry_name.get().strip() or "Custom_User",
                'age': age_val,
                'occupation': combo_occ.get(),
                'interests': combo_int.get(),
                'budget': combo_bud.get(),
            }
            self.current_user = build_full_persona(custom_data)
            self.refresh_persona_display()
            self.action_rate_features()
            dlg.destroy()

        ttk.Button(f, text="Apply Custom Persona", style="Accent.TButton", command=save).grid(row=5, column=0, columnspan=2, pady=20)


if __name__ == "__main__":
    root = tk.Tk()
    app = SurveyEngineUI(root)
    root.mainloop()
