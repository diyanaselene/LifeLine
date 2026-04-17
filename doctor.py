from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import TYPE_CHECKING

from appointment_ui import APPOINTMENT_COLUMNS_BASIC, get_selected_tree_id, load_datetime_widget, populate_tree, set_combo_values
from appointments import get_appointment_by_id, search_filter_appointments, update_appointment
from ui_helpers import COLORS, build_header, configure_columns, parse_datetime
from ui_widgets import DateTimeField
from user_service import get_role_user_map

if TYPE_CHECKING:
    from app import App


class DoctorDashboard(tk.Frame):
    def __init__(self, parent, app: App):
        super().__init__(parent, bg=COLORS["bg"])
        self.app = app
        self.selected_appt_id: int | None = None
        self.patient_map: dict[str, int] = {}

        build_header(
            self,
            f"Doctor Dashboard · {app.current_user['username']}",
            app.logout,
        )

        body = tk.Frame(self, bg=COLORS["bg"])
        body.pack(fill="both", expand=True)
        body.grid_columnconfigure(0, weight=3)
        body.grid_columnconfigure(1, weight=2)

        left = tk.Frame(body, bg=COLORS["surface"], highlightthickness=1, highlightbackground=COLORS["border"], padx=16, pady=16)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        right = tk.Frame(body, bg=COLORS["surface"], highlightthickness=1, highlightbackground=COLORS["border"], padx=16, pady=16)
        right.grid(row=0, column=1, sticky="nsew")

        tk.Label(left, text="My appointments", font=("Segoe UI", 14, "bold"), bg=COLORS["surface"], fg=COLORS["text"]).pack(anchor="w")

        filter_row = tk.Frame(left, bg=COLORS["surface"])
        filter_row.pack(anchor="w", pady=(6, 10))

        tk.Label(
            filter_row,
            text="Filter Status:",
            bg=COLORS["surface"],
            fg=COLORS["text"]
        ).pack(side="left", padx=(0,5))

        self.status_filter = ttk.Combobox(
            filter_row,
            values=["All", "Scheduled", "Completed", "Cancelled"],
            state="readonly",
            width=15
        )

        self.status_filter.set("All")
        self.status_filter.pack(side="left")
        self.status_filter.bind("<<ComboboxSelected>>", lambda e: self.refresh())

        search_row = tk.Frame(left, bg=COLORS["surface"])
        search_row.pack(anchor="w", pady=(6, 10), fill="x")

        tk.Label(
            search_row,
            text="Search:",
            bg=COLORS["surface"],
            fg=COLORS["text"]
        ).pack(side="left", padx=(0, 5))

        self.search_var = tk.StringVar()

        search_entry = ttk.Entry(search_row, textvariable=self.search_var, width=28)
        search_entry.pack(side="left", padx=(0, 6))
        search_entry.bind("<KeyRelease>", lambda e: self.refresh())

        ttk.Button(
            search_row,
            text="Search",
            command=self.refresh
        ).pack(side="left", padx=(0, 6))

        ttk.Button(
            search_row,
            text="Clear",
            command=self.clear_search
        ).pack(side="left")

        ttk.Button(
            filter_row,
            text="Apply",
            command=self.refresh
        ).pack(side="left", padx=5)

        self.tree = ttk.Treeview(left, height=15)
        configure_columns(self.tree, APPOINTMENT_COLUMNS_BASIC)
        self.tree.pack(fill="both", expand=True, pady=(12, 0))

        actions = tk.Frame(left, bg=COLORS["surface"])
        actions.pack(anchor="w", pady=(12, 0))
        ttk.Button(actions, text="Refresh", style="Secondary.TButton", command=self.refresh).pack(side="left", padx=(0, 8))
        ttk.Button(actions, text="Load Selected", style="Secondary.TButton", command=self.load_selected).pack(side="left")

        tk.Label(right, text="Edit appointment", font=("Segoe UI", 14, "bold"), bg=COLORS["surface"], fg=COLORS["text"]).pack(anchor="w")
        tk.Label(right, text="Select a record to edit.", bg=COLORS["surface"], fg=COLORS["muted"], font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 14))

        form = tk.Frame(right, bg=COLORS["surface"])
        form.pack(anchor="w")
        for i, label in enumerate(["Date & time", "Patient"]):
            tk.Label(form, text=label, bg=COLORS["surface"], fg=COLORS["text"], font=("Segoe UI", 10, "bold")).grid(row=i, column=0, sticky="w", pady=7)

        self.dt_field = DateTimeField(form)
        self.patient_combo = ttk.Combobox(form, state="readonly", width=28)
        self.dt_field.grid(row=0, column=1, sticky="w", pady=7)
        self.patient_combo.grid(row=1, column=1, sticky="w", pady=7)

        ttk.Button(right, text="Save Changes", command=self.save_changes).pack(anchor="w", pady=(16, 0))

        self.refresh_patients()
        self.refresh()

    def clear_search(self) -> None:
        self.search_var.set("")
        self.refresh()

    def refresh_patients(self) -> None:
        self.patient_map = get_role_user_map("patient")
        set_combo_values(self.patient_combo, list(self.patient_map))

    def refresh(self) -> None:
        search_term = self.search_var.get().strip()
        status = self.status_filter.get().strip()

        appointments = search_filter_appointments(
            term=search_term,
            status=status,
            doctor_user_id=self.app.current_user["id"],
        )

        populate_tree(
            self.tree,
            appointments,
            lambda row: (row[1], row[2], row[3], row[7])
        )
        self.selected_appt_id = None

    def load_selected(self) -> None:
        appt_id = get_selected_tree_id(self.tree)
        if appt_id is None:
            return

        self.selected_appt_id = appt_id
        dt_text, _doctor_name, patient_name, _status = self.tree.item(str(appt_id), "values")
        load_datetime_widget(self.dt_field, dt_text)
        self.patient_combo.set(patient_name)

    def save_changes(self) -> None:
        if self.selected_appt_id is None:
            messagebox.showwarning("No selection", "Select and load an appointment first.")
            return

        record = get_appointment_by_id(self.selected_appt_id)
        if record is None or record[4] != self.app.current_user["id"]:
            messagebox.showerror("Permission denied", "You can only modify your own appointments.")
            return

        patient_name = self.patient_combo.get().strip()
        patient_id = self.patient_map.get(patient_name)
        if patient_id is None:
            messagebox.showerror("Invalid", "Choose a valid patient.")
            return

        try:
            appointment_dt = parse_datetime(self.dt_field.get_date(), self.dt_field.get_time())
        except ValueError:
            messagebox.showerror("Invalid", "Use a valid date and time.")
            return

        update_appointment(
            appt_id=self.selected_appt_id,
            appt_datetime=appointment_dt.strftime("%Y-%m-%d %H:%M"),
            doctor_name=self.app.current_user["username"],
            patient_name=patient_name,
            doctor_user_id=self.app.current_user["id"],
            patient_user_id=patient_id,
            status=record[6],
            actor_user=self.app.current_user,
        )
        messagebox.showinfo("Saved", "Appointment updated.")
        self.refresh()
