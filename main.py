"""
Universal Unit Converter
------------------------
A modern Tkinter-based GUI application that converts between units across
multiple categories (Length, Weight, Temperature, Time, Area, Volume).

Features:
    * Category, source-unit, and target-unit dropdowns
    * Input validation with friendly error messages
    * Instant conversion + Convert / Reset buttons
    * Dark / Light theme toggle
    * Recent conversion history panel
    * Clean OOP structure, fully commented

Author : College Mini-Project
Python : 3.8+
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime


# ---------------------------------------------------------------------------
# Conversion logic
# ---------------------------------------------------------------------------

# Linear units are stored as multipliers relative to a base unit.
# value_in_base = value * factor   ->   value_in_target = value_in_base / target_factor
LINEAR_UNITS = {
    "Length": {  # base = meter
        "Kilometer (km)": 1000.0,
        "Meter (m)": 1.0,
        "Centimeter (cm)": 0.01,
        "Millimeter (mm)": 0.001,
    },
    "Weight": {  # base = gram
        "Kilogram (kg)": 1000.0,
        "Gram (g)": 1.0,
        "Milligram (mg)": 0.001,
    },
    "Time": {  # base = second
        "Hours": 3600.0,
        "Minutes": 60.0,
        "Seconds": 1.0,
    },
    "Area": {  # base = square meter
        "Square Meter (m²)": 1.0,
        "Square Kilometer (km²)": 1_000_000.0,
    },
    "Volume": {  # base = milliliter
        "Liter (L)": 1000.0,
        "Milliliter (mL)": 1.0,
    },
}

TEMPERATURE_UNITS = ["Celsius (°C)", "Fahrenheit (°F)", "Kelvin (K)"]

CATEGORIES = ["Length", "Weight", "Temperature", "Time", "Area", "Volume"]


def convert_temperature(value: float, src: str, tgt: str) -> float:
    """Convert temperature between Celsius / Fahrenheit / Kelvin."""
    # Step 1: normalise to Celsius
    if src.startswith("Celsius"):
        c = value
    elif src.startswith("Fahrenheit"):
        c = (value - 32) * 5 / 9
    else:  # Kelvin
        c = value - 273.15

    # Step 2: Celsius -> target
    if tgt.startswith("Celsius"):
        return c
    if tgt.startswith("Fahrenheit"):
        return c * 9 / 5 + 32
    return c + 273.15  # Kelvin


def convert_linear(value: float, src: str, tgt: str, category: str) -> float:
    """Convert linear units (length, weight, time, area, volume)."""
    factors = LINEAR_UNITS[category]
    return value * factors[src] / factors[tgt]


def get_units(category: str):
    """Return the list of units available for a category."""
    if category == "Temperature":
        return TEMPERATURE_UNITS
    return list(LINEAR_UNITS[category].keys())


# ---------------------------------------------------------------------------
# Theme definitions
# ---------------------------------------------------------------------------
THEMES = {
    "Light": {
        "bg": "#f4f6fb",
        "panel": "#ffffff",
        "fg": "#1f2937",
        "muted": "#6b7280",
        "accent": "#2563eb",
        "accent_fg": "#ffffff",
        "danger": "#ef4444",
        "border": "#e5e7eb",
        "entry_bg": "#ffffff",
    },
    "Dark": {
        "bg": "#0f172a",
        "panel": "#1e293b",
        "fg": "#f1f5f9",
        "muted": "#94a3b8",
        "accent": "#3b82f6",
        "accent_fg": "#ffffff",
        "danger": "#f87171",
        "border": "#334155",
        "entry_bg": "#0f172a",
    },
}


# ---------------------------------------------------------------------------
# Main application
# ---------------------------------------------------------------------------
class UnitConverterApp(tk.Tk):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self.title("Universal Unit Converter")
        self.geometry("780x560")
        self.minsize(720, 520)

        self.current_theme = "Light"
        self.history = []  # list of strings

        self._build_ui()
        self._apply_theme()
        self._on_category_change()  # populate initial unit lists

    # ----------------------------- UI BUILD --------------------------------
    def _build_ui(self):
        # Header
        self.header = tk.Frame(self)
        self.header.pack(fill="x", padx=20, pady=(20, 10))

        self.title_lbl = tk.Label(
            self.header,
            text="🌐  Universal Unit Converter",
            font=("Segoe UI", 18, "bold"),
        )
        self.title_lbl.pack(side="left")

        self.theme_btn = tk.Button(
            self.header,
            text="🌙 Dark Mode",
            command=self.toggle_theme,
            relief="flat",
            cursor="hand2",
            font=("Segoe UI", 10, "bold"),
            padx=12, pady=6,
        )
        self.theme_btn.pack(side="right")

        # Body container: left = converter, right = history
        self.body = tk.Frame(self)
        self.body.pack(fill="both", expand=True, padx=20, pady=10)
        self.body.columnconfigure(0, weight=3)
        self.body.columnconfigure(1, weight=2)
        self.body.rowconfigure(0, weight=1)

        # ---- Converter panel
        self.panel = tk.Frame(self.body, bd=0, highlightthickness=1)
        self.panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        self._row_label("Category").grid(row=0, column=0, sticky="w", padx=16, pady=(18, 4))
        self.category_var = tk.StringVar(value=CATEGORIES[0])
        self.category_cb = ttk.Combobox(
            self.panel, textvariable=self.category_var,
            values=CATEGORIES, state="readonly", font=("Segoe UI", 11),
        )
        self.category_cb.grid(row=1, column=0, columnspan=2, sticky="ew", padx=16)
        self.category_cb.bind("<<ComboboxSelected>>", lambda e: self._on_category_change())

        self._row_label("Value").grid(row=2, column=0, sticky="w", padx=16, pady=(14, 4))
        self.value_var = tk.StringVar()
        self.value_entry = tk.Entry(
            self.panel, textvariable=self.value_var,
            font=("Segoe UI", 12), relief="flat", bd=6,
        )
        self.value_entry.grid(row=3, column=0, columnspan=2, sticky="ew", padx=16, ipady=4)
        self.value_entry.bind("<Return>", lambda e: self.convert())

        self._row_label("From").grid(row=4, column=0, sticky="w", padx=16, pady=(14, 4))
        self._row_label("To").grid(row=4, column=1, sticky="w", padx=16, pady=(14, 4))

        self.from_var = tk.StringVar()
        self.to_var = tk.StringVar()
        self.from_cb = ttk.Combobox(self.panel, textvariable=self.from_var,
                                    state="readonly", font=("Segoe UI", 11))
        self.to_cb = ttk.Combobox(self.panel, textvariable=self.to_var,
                                  state="readonly", font=("Segoe UI", 11))
        self.from_cb.grid(row=5, column=0, sticky="ew", padx=(16, 8))
        self.to_cb.grid(row=5, column=1, sticky="ew", padx=(8, 16))

        # Buttons
        btn_frame = tk.Frame(self.panel)
        btn_frame.grid(row=6, column=0, columnspan=2, sticky="ew", padx=16, pady=18)
        btn_frame.columnconfigure(0, weight=1)
        btn_frame.columnconfigure(1, weight=1)

        self.convert_btn = tk.Button(
            btn_frame, text="Convert", command=self.convert,
            relief="flat", cursor="hand2", font=("Segoe UI", 11, "bold"),
            padx=14, pady=10,
        )
        self.convert_btn.grid(row=0, column=0, sticky="ew", padx=(0, 6))

        self.reset_btn = tk.Button(
            btn_frame, text="Reset", command=self.reset,
            relief="flat", cursor="hand2", font=("Segoe UI", 11, "bold"),
            padx=14, pady=10,
        )
        self.reset_btn.grid(row=0, column=1, sticky="ew", padx=(6, 0))

        # Result display
        self.result_var = tk.StringVar(value="Result will appear here")
        self.result_lbl = tk.Label(
            self.panel, textvariable=self.result_var,
            font=("Segoe UI", 14, "bold"), pady=18, wraplength=380, justify="center",
        )
        self.result_lbl.grid(row=7, column=0, columnspan=2, sticky="ew", padx=16, pady=(0, 16))

        self.panel.columnconfigure(0, weight=1)
        self.panel.columnconfigure(1, weight=1)

        # ---- History panel
        self.history_panel = tk.Frame(self.body, bd=0, highlightthickness=1)
        self.history_panel.grid(row=0, column=1, sticky="nsew")

        self.history_title = tk.Label(
            self.history_panel, text="🕘  Recent Conversions",
            font=("Segoe UI", 12, "bold"), anchor="w",
        )
        self.history_title.pack(fill="x", padx=14, pady=(14, 8))

        list_wrap = tk.Frame(self.history_panel)
        list_wrap.pack(fill="both", expand=True, padx=14, pady=(0, 8))

        self.history_list = tk.Listbox(
            list_wrap, font=("Segoe UI", 10), relief="flat",
            activestyle="none", borderwidth=0, highlightthickness=0,
        )
        scroll = ttk.Scrollbar(list_wrap, orient="vertical", command=self.history_list.yview)
        self.history_list.configure(yscrollcommand=scroll.set)
        self.history_list.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        self.clear_history_btn = tk.Button(
            self.history_panel, text="Clear History",
            command=self.clear_history, relief="flat", cursor="hand2",
            font=("Segoe UI", 10, "bold"), pady=6,
        )
        self.clear_history_btn.pack(fill="x", padx=14, pady=(0, 14))

        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        self.status = tk.Label(self, textvariable=self.status_var,
                               anchor="w", font=("Segoe UI", 9), pady=6, padx=20)
        self.status.pack(fill="x", side="bottom")

    def _row_label(self, text):
        """Helper to create a styled section label."""
        lbl = tk.Label(self.panel, text=text, font=("Segoe UI", 10, "bold"))
        return lbl

    # ----------------------------- THEMING ---------------------------------
    def _apply_theme(self):
        t = THEMES[self.current_theme]

        # ttk style for comboboxes
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TCombobox",
                        fieldbackground=t["entry_bg"], background=t["panel"],
                        foreground=t["fg"], arrowcolor=t["fg"], bordercolor=t["border"])
        style.map("TCombobox", fieldbackground=[("readonly", t["entry_bg"])],
                  foreground=[("readonly", t["fg"])])

        self.configure(bg=t["bg"])
        for w in (self.header, self.body):
            w.configure(bg=t["bg"])
        self.title_lbl.configure(bg=t["bg"], fg=t["fg"])
        self.status.configure(bg=t["bg"], fg=t["muted"])

        # Panels
        for panel in (self.panel, self.history_panel):
            panel.configure(bg=t["panel"], highlightbackground=t["border"],
                            highlightcolor=t["border"])
        for child in self.panel.winfo_children():
            self._theme_widget(child, t)
        for child in self.history_panel.winfo_children():
            self._theme_widget(child, t)

        # Buttons
        self.theme_btn.configure(bg=t["panel"], fg=t["fg"],
                                 activebackground=t["border"], activeforeground=t["fg"])
        self.convert_btn.configure(bg=t["accent"], fg=t["accent_fg"],
                                   activebackground=t["accent"], activeforeground=t["accent_fg"])
        self.reset_btn.configure(bg=t["border"], fg=t["fg"],
                                 activebackground=t["muted"], activeforeground=t["accent_fg"])
        self.clear_history_btn.configure(bg=t["border"], fg=t["fg"],
                                         activebackground=t["muted"],
                                         activeforeground=t["accent_fg"])

        # Result + history list
        self.result_lbl.configure(bg=t["panel"], fg=t["accent"])
        self.history_list.configure(bg=t["panel"], fg=t["fg"],
                                    selectbackground=t["accent"],
                                    selectforeground=t["accent_fg"])
        self.value_entry.configure(bg=t["entry_bg"], fg=t["fg"],
                                   insertbackground=t["fg"],
                                   highlightthickness=1,
                                   highlightbackground=t["border"],
                                   highlightcolor=t["accent"])

        self.theme_btn.configure(text="☀️ Light Mode" if self.current_theme == "Dark"
                                 else "🌙 Dark Mode")

    def _theme_widget(self, widget, t):
        """Recursively apply background/foreground where supported."""
        cls = widget.winfo_class()
        try:
            if cls in ("Label",):
                widget.configure(bg=t["panel"], fg=t["fg"])
            elif cls in ("Frame",):
                widget.configure(bg=t["panel"])
                for c in widget.winfo_children():
                    self._theme_widget(c, t)
        except tk.TclError:
            pass

    def toggle_theme(self):
        self.current_theme = "Dark" if self.current_theme == "Light" else "Light"
        self._apply_theme()
        self.status_var.set(f"Switched to {self.current_theme} mode")

    # ----------------------------- ACTIONS ---------------------------------
    def _on_category_change(self):
        units = get_units(self.category_var.get())
        self.from_cb.configure(values=units)
        self.to_cb.configure(values=units)
        self.from_var.set(units[0])
        self.to_var.set(units[1] if len(units) > 1 else units[0])
        self.result_var.set("Result will appear here")

    def convert(self):
        category = self.category_var.get()
        src, tgt = self.from_var.get(), self.to_var.get()
        raw = self.value_var.get().strip()

        if not raw:
            self._error("Please enter a value to convert.")
            return
        try:
            value = float(raw)
        except ValueError:
            self._error("Invalid number. Please enter a numeric value.")
            return

        # Domain validation
        if category in ("Length", "Weight", "Time", "Area", "Volume") and value < 0:
            self._error("Value cannot be negative for this category.")
            return
        if category == "Temperature" and src.startswith("Kelvin") and value < 0:
            self._error("Kelvin temperature cannot be negative.")
            return

        try:
            if category == "Temperature":
                result = convert_temperature(value, src, tgt)
            else:
                result = convert_linear(value, src, tgt, category)
        except Exception as e:  # safety net
            self._error(f"Conversion failed: {e}")
            return

        pretty = f"{value:g} {src}  =  {result:.6g} {tgt}"
        self.result_var.set(pretty)
        self.status_var.set("Conversion successful")
        self._add_history(pretty)

    def reset(self):
        self.value_var.set("")
        self.result_var.set("Result will appear here")
        self.status_var.set("Cleared")
        self.value_entry.focus_set()

    def clear_history(self):
        self.history.clear()
        self.history_list.delete(0, tk.END)
        self.status_var.set("History cleared")

    def _add_history(self, text):
        stamp = datetime.now().strftime("%H:%M:%S")
        entry = f"[{stamp}] {text}"
        self.history.insert(0, entry)
        self.history_list.insert(0, entry)
        # keep last 50
        if len(self.history) > 50:
            self.history.pop()
            self.history_list.delete(tk.END)

    def _error(self, msg):
        self.status_var.set("⚠ " + msg)
        messagebox.showerror("Input Error", msg)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def main():
    app = UnitConverterApp()
    app.mainloop()


if __name__ == "__main__":
    main()
