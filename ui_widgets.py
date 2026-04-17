from __future__ import annotations

import calendar as calendar_mod
from datetime import datetime
import tkinter as tk
from tkinter import ttk

from ui_helpers import COLORS, DATE_FORMAT, TIME_FORMAT, set_entry_text


class CalendarDialog(tk.Toplevel):
    def __init__(self, parent: tk.Widget, initial_date: str = ""):
        super().__init__(parent)
        self.title("Select Date")
        self.configure(bg=COLORS["surface"])
        self.resizable(False, False)
        self.transient(parent.winfo_toplevel())
        self.grab_set()
        self.result: str | None = None

        try:
            current = datetime.strptime(initial_date, DATE_FORMAT) if initial_date else datetime.today()
        except ValueError:
            current = datetime.today()

        self.year = current.year
        self.month = current.month
        self.selected_day = current.day

        shell = tk.Frame(self, bg=COLORS["surface"], padx=14, pady=14)
        shell.pack(fill="both", expand=True)

        header = tk.Frame(shell, bg=COLORS["surface"])
        header.pack(fill="x", pady=(0, 10))
        ttk.Button(header, text="←", width=3, style="Secondary.TButton", command=self.prev_month).pack(side="left")
        self.title_label = tk.Label(header, bg=COLORS["surface"], fg=COLORS["text"], font=("Segoe UI", 11, "bold"))
        self.title_label.pack(side="left", expand=True)
        ttk.Button(header, text="→", width=3, style="Secondary.TButton", command=self.next_month).pack(side="right")

        self.days_frame = tk.Frame(shell, bg=COLORS["surface"])
        self.days_frame.pack()

        footer = tk.Frame(shell, bg=COLORS["surface"])
        footer.pack(fill="x", pady=(12, 0))
        ttk.Button(footer, text="Today", style="Secondary.TButton", command=self.set_today).pack(side="left")
        ttk.Button(footer, text="Cancel", style="Secondary.TButton", command=self.destroy).pack(side="right")

        self.render()
        self.wait_window(self)

    def render(self) -> None:
        for widget in self.days_frame.winfo_children():
            widget.destroy()

        self.title_label.config(text=f"{calendar_mod.month_name[self.month]} {self.year}")

        for index, name in enumerate(["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]):
            tk.Label(
                self.days_frame,
                text=name,
                bg=COLORS["surface"],
                fg=COLORS["muted"],
                width=4,
                font=("Segoe UI", 9, "bold"),
            ).grid(row=0, column=index, padx=2, pady=2)

        month_days = calendar_mod.Calendar(firstweekday=0).monthdayscalendar(self.year, self.month)
        for row_idx, week in enumerate(month_days, start=1):
            for col_idx, day in enumerate(week):
                if day == 0:
                    tk.Label(self.days_frame, text="", bg=COLORS["surface"], width=4).grid(row=row_idx, column=col_idx, padx=2, pady=2)
                    continue
                btn = tk.Button(
                    self.days_frame,
                    text=str(day),
                    width=4,
                    bd=0,
                    relief="flat",
                    cursor="hand2",
                    command=lambda value=day: self.select_day(value),
                )
                if day == self.selected_day:
                    btn.configure(bg=COLORS["primary"], fg="white", activebackground=COLORS["primary_dark"], activeforeground="white")
                else:
                    btn.configure(bg=COLORS["surface_alt"], fg=COLORS["text"], activebackground="#dde6f0", activeforeground=COLORS["text"])
                btn.grid(row=row_idx, column=col_idx, padx=2, pady=2)

    def prev_month(self) -> None:
        self.month -= 1
        if self.month == 0:
            self.month = 12
            self.year -= 1
        self.selected_day = 1
        self.render()

    def next_month(self) -> None:
        self.month += 1
        if self.month == 13:
            self.month = 1
            self.year += 1
        self.selected_day = 1
        self.render()

    def set_today(self) -> None:
        today = datetime.today()
        self.year, self.month, self.selected_day = today.year, today.month, today.day
        self.result = today.strftime(DATE_FORMAT)
        self.destroy()

    def select_day(self, day: int) -> None:
        self.selected_day = day
        self.result = datetime(self.year, self.month, day).strftime(DATE_FORMAT)
        self.destroy()


class TimeDialog(tk.Toplevel):
    def __init__(self, parent: tk.Widget, initial_time: str = ""):
        super().__init__(parent)
        self.title("Select Time")
        self.configure(bg=COLORS["surface"])
        self.resizable(False, False)
        self.transient(parent.winfo_toplevel())
        self.grab_set()
        self.result: str | None = None

        try:
            current = datetime.strptime(initial_time, TIME_FORMAT) if initial_time else datetime.now()
        except ValueError:
            current = datetime.now()

        shell = tk.Frame(self, bg=COLORS["surface"], padx=16, pady=16)
        shell.pack(fill="both", expand=True)

        tk.Label(shell, text="Hour", bg=COLORS["surface"], fg=COLORS["text"], font=("Segoe UI", 10, "bold")).grid(row=0, column=0, padx=6, pady=(0, 6))
        tk.Label(shell, text="Minute", bg=COLORS["surface"], fg=COLORS["text"], font=("Segoe UI", 10, "bold")).grid(row=0, column=1, padx=6, pady=(0, 6))

        self.hour_var = tk.StringVar(value=f"{current.hour:02d}")
        self.minute_var = tk.StringVar(value=f"{current.minute:02d}")
        ttk.Spinbox(shell, from_=0, to=23, wrap=True, textvariable=self.hour_var, width=6, format="%02.0f").grid(row=1, column=0, padx=6)
        ttk.Spinbox(shell, values=[f"{minute:02d}" for minute in range(60)], wrap=True, textvariable=self.minute_var, width=6).grid(row=1, column=1, padx=6)

        buttons = tk.Frame(shell, bg=COLORS["surface"])
        buttons.grid(row=2, column=0, columnspan=2, pady=(14, 0), sticky="ew")
        ttk.Button(buttons, text="Now", style="Secondary.TButton", command=self.set_now).pack(side="left")
        ttk.Button(buttons, text="Cancel", style="Secondary.TButton", command=self.destroy).pack(side="right", padx=(8, 0))
        ttk.Button(buttons, text="Apply", command=self.apply).pack(side="right")

        self.wait_window(self)

    def set_now(self) -> None:
        now = datetime.now()
        self.result = now.strftime(TIME_FORMAT)
        self.destroy()

    def apply(self) -> None:
        try:
            hour = int(self.hour_var.get())
            minute = int(self.minute_var.get())
        except ValueError:
            return
        hour = max(0, min(23, hour))
        minute = max(0, min(59, minute))
        self.result = f"{hour:02d}:{minute:02d}"
        self.destroy()


class DateTimeField(tk.Frame):
    def __init__(self, parent: tk.Widget):
        super().__init__(parent, bg=COLORS["surface"])
        self.date_entry = ttk.Entry(self, width=10, state="readonly")
        self.time_entry = ttk.Entry(self, width=8, state="readonly")
        self.date_entry.pack(side="left")
        ttk.Button(self, text="📅", style="Tertiary.TButton", command=self.pick_date, width=3).pack(side="left", padx=(2, 10))
        self.time_entry.pack(side="left")
        ttk.Button(self, text="🕓", style="Tertiary.TButton", command=self.pick_time, width=3).pack(side="left", padx=(2, 0))

    def pick_date(self) -> None:
        dialog = CalendarDialog(self, self.get_date())
        if dialog.result:
            set_entry_text(self.date_entry, dialog.result)

    def pick_time(self) -> None:
        dialog = TimeDialog(self, self.get_time())
        if dialog.result:
            set_entry_text(self.time_entry, dialog.result)

    def get_date(self) -> str:
        return self.date_entry.get().strip()

    def get_time(self) -> str:
        return self.time_entry.get().strip()

    def set_datetime_parts(self, date_text: str, time_text: str) -> None:
        set_entry_text(self.date_entry, date_text)
        set_entry_text(self.time_entry, time_text)

    def clear(self) -> None:
        set_entry_text(self.date_entry, "")
        set_entry_text(self.time_entry, "")
