import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import datetime
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import database

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

INCOME_CATS  = ["Salary", "Freelance", "Business", "Investment", "Gift", "Other"]
EXPENSE_CATS = ["Food", "Transport", "Rent", "Utilities", "Shopping",
                "Health", "Education", "Entertainment", "Other"]

PALETTE = ["#00c896","#f9a825","#ef5350","#42a5f5",
           "#ab47bc","#26c6da","#ff7043","#66bb6a","#ec407a"]

plt.rcParams.update({
    "figure.facecolor":  "#0d1f1a",
    "axes.facecolor":    "#0d1f1a",
    "axes.edgecolor":    "#1a3a2a",
    "text.color":        "#d4f5e2",
    "axes.labelcolor":   "#d4f5e2",
    "xtick.color":       "#7abf9a",
    "ytick.color":       "#7abf9a",
    "axes.titlecolor":   "#00c896",
    "axes.titlesize":    13,
    "axes.titleweight":  "bold",
    "font.family":       "DejaVu Sans",
    "grid.color":        "#1a3a2a",
    "grid.linestyle":    "--",
    "grid.alpha":        0.5,
})

# ══════════════════════════════════════════════════════════════════════════════
class App(ctk.CTk):
    def __init__(self, username="User"):
        super().__init__()
        self.title("Khoroch Koto — খরচ কতো")
        self.geometry("1150x700")
        self.minsize(950, 620)
        self.configure(fg_color="#0a1a12")
        self._username = username
        database.create_table()
        self._build_sidebar()
        self._build_main()
        self._show_tab("dashboard")

    # ── sidebar ───────────────────────────────────────────────────────────────
    def _build_sidebar(self):
        sb = ctk.CTkFrame(self, width=210, corner_radius=0,
                          fg_color="#0d1f1a")
        sb.pack(side="left", fill="y")
        sb.pack_propagate(False)

        # logo block
        logo_block = ctk.CTkFrame(sb, fg_color="#0a2a1e",
                                  corner_radius=14)
        logo_block.pack(fill="x", padx=14, pady=(24, 4))
        ctk.CTkLabel(logo_block, text="খরচ কতো",
                     font=("Segoe UI", 19, "bold"),
                     text_color="#00c896").pack(pady=(12, 0))
        ctk.CTkLabel(logo_block, text="Khoroch Koto",
                     font=("Segoe UI", 11),
                     text_color="#3d9970").pack()
        ctk.CTkLabel(logo_block, text="Personal Finance Tracker",
                     font=("Segoe UI", 10),
                     text_color="#2a6644").pack()
        ctk.CTkLabel(logo_block,
                     text=f"👤 {self._username}",
                     font=("Segoe UI", 11, "bold"),
                     text_color="#00c896").pack(pady=(4, 12))

        ctk.CTkFrame(sb, height=1,
                     fg_color="#1a3a2a").pack(fill="x", padx=14, pady=12)

        self._nav_btns = {}
        nav = [
            ("dashboard", "🏠  Dashboard"),
            ("add",       "➕  Add Entry"),
            ("records",   "📋  Transactions"),
            ("charts",    "📊  Charts"),
            ("search",    "🔍  Search"),
        ]
        for key, label in nav:
            btn = ctk.CTkButton(
                sb, text=label, width=178, height=42,
                corner_radius=10, anchor="w",
                font=("Segoe UI", 13),
                fg_color="transparent",
                hover_color="#0f2e20",
                text_color="#7abf9a",
                command=lambda k=key: self._show_tab(k)
            )
            btn.pack(pady=3, padx=14)
            self._nav_btns[key] = btn

        ctk.CTkFrame(sb, height=1,
                     fg_color="#1a3a2a").pack(fill="x", padx=14, pady=14)

        ctk.CTkButton(sb, text="📤  Export CSV",
                      width=178, height=38, corner_radius=10,
                      fg_color="#0f2e20", hover_color="#1a4a2e",
                      font=("Segoe UI", 12),
                      text_color="#00c896",
                      border_width=1, border_color="#1a5a38",
                      command=self._export_csv).pack(padx=14)

        ctk.CTkLabel(sb, text="v1.0  •  SQLite",
                     font=("Segoe UI", 10),
                     text_color="#2a5a38").pack(side="bottom", pady=14)

    # ── main ──────────────────────────────────────────────────────────────────
    def _build_main(self):
        self._main = ctk.CTkFrame(self, corner_radius=0,
                                  fg_color="#0a1a12")
        self._main.pack(side="left", fill="both", expand=True)
        self._frames = {
            "dashboard": self._build_dashboard(self._main),
            "add":       self._build_add(self._main),
            "records":   self._build_records(self._main),
            "charts":    self._build_charts(self._main),
            "search":    self._build_search(self._main),
        }

    def _show_tab(self, key):
        for f in self._frames.values():
            f.pack_forget()
        self._frames[key].pack(fill="both", expand=True, padx=24, pady=24)
        for k, btn in self._nav_btns.items():
            btn.configure(
                fg_color="#0f2e20" if k == key else "transparent",
                text_color="#00c896" if k == key else "#7abf9a"
            )
        refresh = {
            "dashboard": self._refresh_dashboard,
            "records":   self._load_records,
            "charts":    self._draw_charts,
        }
        if key in refresh:
            refresh[key]()

    # ── dashboard ─────────────────────────────────────────────────────────────
    def _build_dashboard(self, parent):
        f = ctk.CTkFrame(parent, fg_color="transparent")

        ctk.CTkLabel(f, text="Dashboard",
                     font=("Segoe UI", 24, "bold"),
                     text_color="#00c896").pack(anchor="w", pady=(0, 4))
        ctk.CTkLabel(f, text="Your financial overview at a glance",
                     font=("Segoe UI", 12),
                     text_color="#3d7a58").pack(anchor="w", pady=(0, 16))

        self._stat_row = ctk.CTkFrame(f, fg_color="transparent")
        self._stat_row.pack(fill="x", pady=(0, 20))

        self._recent_frame = ctk.CTkScrollableFrame(
            f, label_text="  Recent Transactions",
            label_font=("Segoe UI", 13, "bold"),
            fg_color="#0d1f1a", corner_radius=12,
            label_fg_color="#0a2a1e",
            label_text_color="#00c896")
        self._recent_frame.pack(fill="both", expand=True)
        return f

    def _stat_card(self, parent, title, value, color, icon):
        card = ctk.CTkFrame(parent, fg_color="#0d1f1a",
                            corner_radius=14,
                            border_width=1, border_color="#1a3a2a")
        card.pack(side="left", expand=True, fill="both", padx=6, pady=4)
        ctk.CTkLabel(card, text=icon,
                     font=("Segoe UI", 22)).pack(pady=(16, 2))
        ctk.CTkLabel(card, text=str(value),
                     font=("Segoe UI", 26, "bold"),
                     text_color=color).pack(pady=(0, 2))
        ctk.CTkLabel(card, text=title,
                     font=("Segoe UI", 11),
                     text_color="#3d7a58").pack(pady=(0, 16))

    def _refresh_dashboard(self):
        for w in self._stat_row.winfo_children():
            w.destroy()
        for w in self._recent_frame.winfo_children():
            w.destroy()

        income, expense, balance = database.get_summary()
        bal_color = "#00c896" if balance >= 0 else "#ef5350"
        self._stat_card(self._stat_row, "Total Income",
                        f"৳{income:,.0f}", "#00c896", "💵")
        self._stat_card(self._stat_row, "Total Expense",
                        f"৳{expense:,.0f}", "#ef5350", "💸")
        self._stat_card(self._stat_row, "Balance",
                        f"৳{balance:,.0f}", bal_color, "🏦")

        rows = database.get_all_transactions()[:10]

        header = ctk.CTkFrame(self._recent_frame, fg_color="transparent")
        header.pack(fill="x", padx=8, pady=(4, 2))
        for txt, w in [("Date", 95), ("Type", 85), ("Category", 115),
                       ("Description", 210), ("Amount", 110)]:
            ctk.CTkLabel(header, text=txt, width=w,
                         font=("Segoe UI", 11, "bold"),
                         text_color="#00c896").pack(side="left")

        for row in rows:
            rid, rtype, cat, amt, desc, date = row
            color = "#00c896" if rtype == "Income" else "#ef5350"
            sign  = "+" if rtype == "Income" else "-"
            bg    = "#0f2e20" if rtype == "Income" else "#2a1010"
            r = ctk.CTkFrame(self._recent_frame,
                             fg_color=bg, corner_radius=8)
            r.pack(fill="x", padx=4, pady=3)
            for txt, w in [(date, 95), (rtype, 85),
                           (cat, 115), (desc or "—", 210)]:
                ctk.CTkLabel(r, text=txt, width=w,
                             font=("Segoe UI", 12),
                             text_color="#a0d4b8").pack(side="left", padx=4)
            ctk.CTkLabel(r, text=f"{sign}৳{amt:,.0f}", width=110,
                         font=("Segoe UI", 12, "bold"),
                         text_color=color).pack(side="left")

    # ── add entry ─────────────────────────────────────────────────────────────
    def _build_add(self, parent):
        f = ctk.CTkFrame(parent, fg_color="transparent")

        ctk.CTkLabel(f, text="Add Transaction",
                     font=("Segoe UI", 24, "bold"),
                     text_color="#00c896").pack(anchor="w", pady=(0, 4))
        ctk.CTkLabel(f, text="Record a new income or expense",
                     font=("Segoe UI", 12),
                     text_color="#3d7a58").pack(anchor="w", pady=(0, 16))

        form = ctk.CTkFrame(f, fg_color="#0d1f1a",
                            corner_radius=14,
                            border_width=1, border_color="#1a3a2a")
        form.pack(fill="x")
        form.columnconfigure((0, 1), weight=1)

        # type selector
        self._type_var = ctk.StringVar(value="Expense")
        type_frame = ctk.CTkFrame(form, fg_color="#0a2a1e",
                                  corner_radius=10)
        type_frame.grid(row=0, column=0, columnspan=2,
                        padx=16, pady=(16, 10), sticky="ew")
        ctk.CTkLabel(type_frame, text="Transaction Type",
                     font=("Segoe UI", 12, "bold"),
                     text_color="#3d9970").pack(side="left", padx=16)
        for t, icon in [("Income", "💵"), ("Expense", "💸")]:
            ctk.CTkRadioButton(
                type_frame, text=f"{icon} {t}",
                variable=self._type_var, value=t,
                font=("Segoe UI", 13),
                text_color="#a0d4b8",
                fg_color="#00c896",
                hover_color="#00a87a",
                command=self._update_categories
            ).pack(side="left", padx=16, pady=12)

        # labels row
        for col, txt in [(0, "Category"), (1, "Amount (৳)")]:
            ctk.CTkLabel(form, text=txt,
                         font=("Segoe UI", 12),
                         text_color="#3d9970").grid(
                row=1, column=col, padx=16, pady=(10, 0), sticky="w")

        self._cat_var = ctk.StringVar(value="Food")
        self._cat_menu = ctk.CTkOptionMenu(
            form, values=EXPENSE_CATS,
            variable=self._cat_var,
            width=240, height=40, corner_radius=8,
            font=("Segoe UI", 13),
            fg_color="#0f2e20",
            button_color="#1a5a38",
            button_hover_color="#1a6a40",
            text_color="#a0d4b8",
            dropdown_fg_color="#0d1f1a",
            dropdown_text_color="#a0d4b8",
            dropdown_hover_color="#0f2e20")
        self._cat_menu.grid(row=2, column=0,
                            padx=16, pady=6, sticky="ew")

        self._e_amount = ctk.CTkEntry(
            form, placeholder_text="e.g. 500",
            width=240, height=40, corner_radius=8,
            font=("Segoe UI", 13),
            fg_color="#0f2e20", border_color="#1a5a38",
            text_color="#d4f5e2",
            placeholder_text_color="#3d7a58")
        self._e_amount.grid(row=2, column=1,
                            padx=16, pady=6, sticky="ew")

        ctk.CTkLabel(form, text="Description (optional)",
                     font=("Segoe UI", 12),
                     text_color="#3d9970").grid(
            row=3, column=0, columnspan=2,
            padx=16, pady=(10, 0), sticky="w")
        self._e_desc = ctk.CTkEntry(
            form, placeholder_text="e.g. Lunch at canteen",
            height=40, corner_radius=8,
            font=("Segoe UI", 13),
            fg_color="#0f2e20", border_color="#1a5a38",
            text_color="#d4f5e2",
            placeholder_text_color="#3d7a58")
        self._e_desc.grid(row=4, column=0, columnspan=2,
                          padx=16, pady=6, sticky="ew")

        ctk.CTkLabel(form, text="Date",
                     font=("Segoe UI", 12),
                     text_color="#3d9970").grid(
            row=5, column=0, padx=16, pady=(10, 0), sticky="w")
        self._e_date = ctk.CTkEntry(
            form, placeholder_text="YYYY-MM-DD",
            width=240, height=40, corner_radius=8,
            font=("Segoe UI", 13),
            fg_color="#0f2e20", border_color="#1a5a38",
            text_color="#d4f5e2",
            placeholder_text_color="#3d7a58")
        self._e_date.grid(row=6, column=0,
                          padx=16, pady=6, sticky="ew")
        self._e_date.insert(0, datetime.today().strftime("%Y-%m-%d"))

        btn_row = ctk.CTkFrame(form, fg_color="transparent")
        btn_row.grid(row=7, column=0, columnspan=2, pady=18)

        ctk.CTkButton(btn_row, text="💾  Save Transaction",
                      width=200, height=44, corner_radius=10,
                      font=("Segoe UI", 13, "bold"),
                      fg_color="#00c896", hover_color="#00a87a",
                      text_color="#0a1a12",
                      command=self._save_transaction).pack(
                          side="left", padx=8)
        ctk.CTkButton(btn_row, text="🗑  Clear",
                      width=120, height=44, corner_radius=10,
                      font=("Segoe UI", 13),
                      fg_color="#0f2e20", hover_color="#1a4a2e",
                      text_color="#7abf9a",
                      border_width=1, border_color="#1a5a38",
                      command=self._clear_add).pack(side="left", padx=8)

        self._add_msg = ctk.CTkLabel(f, text="",
                                     font=("Segoe UI", 13))
        self._add_msg.pack(pady=10)
        return f

    def _update_categories(self):
        cats = INCOME_CATS if self._type_var.get() == "Income" else EXPENSE_CATS
        self._cat_menu.configure(values=cats)
        self._cat_var.set(cats[0])

    def _save_transaction(self):
        t     = self._type_var.get()
        cat   = self._cat_var.get()
        amt_s = self._e_amount.get().strip()
        desc  = self._e_desc.get().strip()
        date  = self._e_date.get().strip()

        if not amt_s or not date:
            self._add_msg.configure(
                text="⚠ Amount and Date are required.",
                text_color="#ef5350")
            return
        try:
            amt = float(amt_s)
            if amt <= 0:
                raise ValueError
        except ValueError:
            self._add_msg.configure(
                text="⚠ Enter a valid positive number for amount.",
                text_color="#ef5350")
            return
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            self._add_msg.configure(
                text="⚠ Date must be YYYY-MM-DD format.",
                text_color="#ef5350")
            return

        ok, msg = database.add_transaction(t, cat, amt, desc, date)
        self._add_msg.configure(
            text=msg,
            text_color="#00c896" if ok else "#ef5350")
        if ok:
            self._clear_add()

    def _clear_add(self):
        self._e_amount.delete(0, "end")
        self._e_desc.delete(0, "end")
        self._e_date.delete(0, "end")
        self._e_date.insert(0, datetime.today().strftime("%Y-%m-%d"))
        self._add_msg.configure(text="")

    # ── records ───────────────────────────────────────────────────────────────
    def _build_records(self, parent):
        f = ctk.CTkFrame(parent, fg_color="transparent")

        hdr = ctk.CTkFrame(f, fg_color="transparent")
        hdr.pack(fill="x", pady=(0, 16))
        ctk.CTkLabel(hdr, text="All Transactions",
                     font=("Segoe UI", 24, "bold"),
                     text_color="#00c896").pack(side="left")
        ctk.CTkButton(hdr, text="🔄 Refresh", width=110, height=34,
                      corner_radius=8,
                      fg_color="#0f2e20", hover_color="#1a4a2e",
                      text_color="#00c896",
                      border_width=1, border_color="#1a5a38",
                      command=self._load_records).pack(side="right")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("KK.Treeview",
                        background="#0d1f1a",
                        foreground="#a0d4b8",
                        rowheight=32,
                        fieldbackground="#0d1f1a",
                        borderwidth=0,
                        font=("Segoe UI", 12))
        style.configure("KK.Treeview.Heading",
                        background="#0a2a1e",
                        foreground="#00c896",
                        font=("Segoe UI", 12, "bold"),
                        relief="flat")
        style.map("KK.Treeview",
                  background=[("selected", "#0f3a28")])

        cols = ("ID", "Type", "Category", "Amount", "Description", "Date")
        tf = ctk.CTkFrame(f, fg_color="#0d1f1a",
                          corner_radius=12,
                          border_width=1, border_color="#1a3a2a")
        tf.pack(fill="both", expand=True)

        self._tree = ttk.Treeview(tf, columns=cols,
                                  show="headings", style="KK.Treeview")
        widths = [50, 90, 120, 100, 260, 120]
        for col, w in zip(cols, widths):
            self._tree.heading(col, text=col)
            self._tree.column(col, width=w, anchor="center")

        vsb = ttk.Scrollbar(tf, orient="vertical",
                            command=self._tree.yview)
        self._tree.configure(yscrollcommand=vsb.set)
        self._tree.pack(side="left", fill="both",
                        expand=True, padx=4, pady=4)
        vsb.pack(side="right", fill="y", pady=4)

        ctk.CTkButton(f, text="🗑  Delete Selected",
                      width=180, height=38, corner_radius=10,
                      fg_color="#2a1010", hover_color="#3a1818",
                      text_color="#ef5350",
                      border_width=1, border_color="#5a1a1a",
                      command=self._delete_selected).pack(
                          anchor="w", pady=12)
        return f

    def _load_records(self):
        self._tree.delete(*self._tree.get_children())
        for row in database.get_all_transactions():
            self._tree.insert("", "end", values=row)

    def _delete_selected(self):
        sel = self._tree.selection()
        if not sel:
            messagebox.showinfo("Delete", "Select a transaction first.")
            return
        vals = self._tree.item(sel[0])["values"]
        if messagebox.askyesno("Confirm", "Delete this transaction?"):
            database.delete_transaction(vals[0])
            self._load_records()

    # ── charts ────────────────────────────────────────────────────────────────
    def _build_charts(self, parent):
        f = ctk.CTkFrame(parent, fg_color="transparent")
        ctk.CTkLabel(f, text="Charts & Analytics",
                     font=("Segoe UI", 24, "bold"),
                     text_color="#00c896").pack(anchor="w", pady=(0, 4))
        ctk.CTkLabel(f, text="Visual breakdown of your spending",
                     font=("Segoe UI", 12),
                     text_color="#3d7a58").pack(anchor="w", pady=(0, 16))
        self._chart_container = ctk.CTkFrame(
            f, fg_color="#0d1f1a",
            corner_radius=14,
            border_width=1, border_color="#1a3a2a")
        self._chart_container.pack(fill="both", expand=True)
        return f

    def _draw_charts(self):
        for w in self._chart_container.winfo_children():
            w.destroy()

        cat_data     = database.get_expense_by_category()
        monthly_data = database.get_monthly_data()

        fig, axes = plt.subplots(1, 2, figsize=(11, 4.4))
        fig.patch.set_facecolor("#0d1f1a")

        # pie
        ax1 = axes[0]
        if cat_data:
            labels = [r[0] for r in cat_data]
            sizes  = [r[1] for r in cat_data]
            colors = PALETTE[:len(sizes)]
            wedges, texts, autotexts = ax1.pie(
                sizes, labels=None, colors=colors,
                autopct="%1.0f%%", startangle=140,
                pctdistance=0.78,
                wedgeprops={"linewidth": 0,
                            "edgecolor": "#0d1f1a"})
            for at in autotexts:
                at.set_fontsize(10)
                at.set_color("#ffffff")
            legend_patches = [
                mpatches.Patch(
                    color=colors[i],
                    label=f"{labels[i]}  ৳{sizes[i]:,.0f}")
                for i in range(len(labels))
            ]
            ax1.legend(handles=legend_patches,
                       loc="lower center",
                       bbox_to_anchor=(0.5, -0.28),
                       ncol=2, fontsize=9,
                       framealpha=0,
                       labelcolor="#a0d4b8")
        else:
            ax1.text(0.5, 0.5, "No expense data yet",
                     ha="center", va="center",
                     color="#3d7a58", fontsize=12)
            ax1.set_axis_off()
        ax1.set_title("Expenses by Category")

        # bar
        ax2 = axes[1]
        if monthly_data:
            months_income  = {}
            months_expense = {}
            for month, rtype, total in monthly_data:
                if rtype == "Income":
                    months_income[month]  = total
                else:
                    months_expense[month] = total

            all_months = sorted(
                set(list(months_income.keys()) +
                    list(months_expense.keys())))
            x     = range(len(all_months))
            width = 0.35
            inc_v = [months_income.get(m, 0)  for m in all_months]
            exp_v = [months_expense.get(m, 0) for m in all_months]

            ax2.bar([i - width/2 for i in x], inc_v,
                    width, color="#00c896",
                    label="Income", linewidth=0)
            ax2.bar([i + width/2 for i in x], exp_v,
                    width, color="#ef5350",
                    label="Expense", linewidth=0)

            ax2.set_xticks(list(x))
            ax2.set_xticklabels(
                [m[5:] if len(m) == 7 else m for m in all_months],
                fontsize=9)
            ax2.legend(fontsize=10, framealpha=0,
                       labelcolor="#a0d4b8")
            ax2.yaxis.grid(True)
            ax2.set_axisbelow(True)
        else:
            ax2.text(0.5, 0.5, "No data yet — add some transactions!",
                     ha="center", va="center",
                     color="#3d7a58", fontsize=12)
            ax2.set_axis_off()
        ax2.set_title("Monthly Income vs Expense")

        plt.tight_layout(pad=2.0)
        canvas = FigureCanvasTkAgg(fig, master=self._chart_container)
        canvas.draw()
        canvas.get_tk_widget().pack(
            fill="both", expand=True, padx=8, pady=8)

    # ── search ────────────────────────────────────────────────────────────────
    def _build_search(self, parent):
        f = ctk.CTkFrame(parent, fg_color="transparent")
        ctk.CTkLabel(f, text="Search Transactions",
                     font=("Segoe UI", 24, "bold"),
                     text_color="#00c896").pack(anchor="w", pady=(0, 4))
        ctk.CTkLabel(f, text="Filter by type, category or description",
                     font=("Segoe UI", 12),
                     text_color="#3d7a58").pack(anchor="w", pady=(0, 16))

        bar = ctk.CTkFrame(f, fg_color="transparent")
        bar.pack(fill="x", pady=(0, 16))
        self._sv = ctk.StringVar()
        self._sv.trace_add("write", lambda *_: self._do_search())

        ctk.CTkEntry(bar, textvariable=self._sv,
                     placeholder_text="Search by type, category or description…",
                     height=44, corner_radius=10,
                     font=("Segoe UI", 14),
                     fg_color="#0f2e20",
                     border_color="#1a5a38",
                     text_color="#d4f5e2",
                     placeholder_text_color="#3d7a58").pack(
                         side="left", fill="x",
                         expand=True, padx=(0, 10))

        ctk.CTkButton(bar, text="Search",
                      width=110, height=44,
                      corner_radius=10,
                      fg_color="#00c896",
                      hover_color="#00a87a",
                      text_color="#0a1a12",
                      font=("Segoe UI", 13, "bold"),
                      command=self._do_search).pack(side="left")

        cols = ("ID", "Type", "Category",
                "Amount", "Description", "Date")
        sf = ctk.CTkFrame(f, fg_color="#0d1f1a",
                          corner_radius=12,
                          border_width=1, border_color="#1a3a2a")
        sf.pack(fill="both", expand=True)

        self._stree = ttk.Treeview(sf, columns=cols,
                                   show="headings",
                                   style="KK.Treeview")
        widths = [50, 90, 120, 100, 260, 120]
        for col, w in zip(cols, widths):
            self._stree.heading(col, text=col)
            self._stree.column(col, width=w, anchor="center")

        vsb2 = ttk.Scrollbar(sf, orient="vertical",
                              command=self._stree.yview)
        self._stree.configure(yscrollcommand=vsb2.set)
        self._stree.pack(side="left", fill="both",
                         expand=True, padx=4, pady=4)
        vsb2.pack(side="right", fill="y", pady=4)

        self._s_count = ctk.CTkLabel(
            f, text="", font=("Segoe UI", 12),
            text_color="#3d7a58")
        self._s_count.pack(anchor="w", pady=6)
        return f

    def _do_search(self):
        q = self._sv.get().strip()
        rows = (database.search_transactions(q)
                if q else database.get_all_transactions())
        self._stree.delete(*self._stree.get_children())
        for row in rows:
            self._stree.insert("", "end", values=row)
        self._s_count.configure(
            text=f"{len(rows)} result(s) found")

    # ── export ────────────────────────────────────────────────────────────────
    def _export_csv(self):
        filename = database.export_to_csv()
        messagebox.showinfo("Export Successful",
                            f"Data saved to:\n{filename}")


# ── run ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = App()
    app.mainloop()