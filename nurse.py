from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import TYPE_CHECKING

from appointment_controller import AppointmentController
from appointment_ui import APPOINTMENT_COLUMNS_BASIC, get_selected_tree_id, load_datetime_widget, populate_tree, set_combo_values
from appointments import appointment_conflict_exists, get_appointment_by_id, search_filter_appointments, update_appointment
from ui_helpers import COLORS, STATUS_OPTIONS, build_header, configure_columns
from ui_helpers import parse_datetime
from ui_widgets import DateTimeField
from user_service import get_role_user_map

if TYPE_CHECKING:
    from app import App


class NurseDashboard(tk.Frame):
    def __init__(self, parent, app: App):
        super().__init__(parent, bg=COLORS["bg"])
        self.app = app

        build_header(
            self,
            f"Nurse Dashboard · {app.current_user['username']}",
            app.logout,
        )

        tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True)
        tabs.add(NurseCreateAppointmentsTab(tabs, app), text="Create")
        tabs.add(NurseManageAppointmentsTab(tabs, app), text="Modify")


class NurseCreateAppointmentsTab(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["bg"], padx=4, pady=10)
        self.app = app
        self.doctor_map: dict[str, int] = {}
        self.patient_map: dict[str, int] = {}
        self.appointment_controller = AppointmentController()

        card = tk.Frame(self, bg=COLORS["surface"], highlightthickness=1, highlightbackground=COLORS["border"], padx=20, pady=20)
        card.pack(fill="x", anchor="n")

        tk.Label(card, text="Create appointment", font=("Segoe UI", 14, "bold"), bg=COLORS["surface"], fg=COLORS["text"]).pack(anchor="w")

        form = tk.Frame(card, bg=COLORS["surface"])
        form.pack(anchor="w")

        labels = ["Date & time", "Doctor", "Patient", "Status"]
        for i, label in enumerate(labels):
            tk.Label(form, text=label, width=14, anchor="w", bg=COLORS["surface"], fg=COLORS["text"], font=("Segoe UI", 10, "bold")).grid(row=i, column=0, padx=(0, 12), pady=7, sticky="w")

        self.dt_field = DateTimeField(form)
        self.doctor_combo = ttk.Combobox(form, state="readonly", width=29)
        self.patient_combo = ttk.Combobox(form, state="readonly", width=29)
        self.status_combo = ttk.Combobox(form, values=STATUS_OPTIONS, state="readonly", width=29)
        self.status_combo.set("Scheduled")

        self.dt_field.grid(row=0, column=1, pady=7, sticky="w")
        self.doctor_combo.grid(row=1, column=1, pady=7, sticky="w")
        self.patient_combo.grid(row=2, column=1, pady=7, sticky="w")
        self.status_combo.grid(row=3, column=1, pady=7, sticky="w")

        buttons = tk.Frame(card, bg=COLORS["surface"])
        buttons.pack(anchor="w", pady=(16, 0))
        ttk.Button(buttons, text="Refresh Users", style="Secondary.TButton", command=self.refresh_users).pack(side="left", padx=(0, 8))
        ttk.Button(buttons, text="Create Appointment", command=self.do_create_appt).pack(side="left")

        self.refresh_users()

    def refresh_users(self) -> None:
        self.doctor_map = get_role_user_map("doctor")
        self.patient_map = get_role_user_map("patient")
        set_combo_values(self.doctor_combo, list(self.doctor_map), select_first=True)
        set_combo_values(self.patient_combo, list(self.patient_map), select_first=True)

    def do_create_appt(self) -> None:
        doctor_name = self.doctor_combo.get().strip()
        patient_name = self.patient_combo.get().strip()
        status = self.status_combo.get().strip()

        if not self.dt_field.get_date() or not self.dt_field.get_time() or not doctor_name or not patient_name:
            messagebox.showwarning("Missing info", "Please fill in all fields.")
            return

        try:
            appointment_dt = parse_datetime(self.dt_field.get_date(), self.dt_field.get_time())
        except ValueError:
            messagebox.showerror("Invalid date/time", "Pick a valid date and time.")
            return

        dt_text = appointment_dt.strftime("%Y-%m-%d %H:%M")
        success, message = self.appointment_controller.create_appointment(
            appt_datetime=dt_text,
            doctor_name=doctor_name,
            patient_name=patient_name,
            doctor_user_id=self.doctor_map[doctor_name],
            patient_user_id=self.patient_map[patient_name],
            status=status,
            actor_user=self.app.current_user,
        )

        if not success:
            messagebox.showerror("Conflict", message)
            return

        messagebox.showinfo("Success", message)
        self.dt_field.clear()


class NurseManageAppointmentsTab(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["bg"], padx=4, pady=10)
        self.app = app
        self.selected_appt_id: int | None = None
        self.doctor_map: dict[str, int] = {}
        self.patient_map: dict[str, int] = {}

        body = tk.Frame(self, bg=COLORS["bg"])
        body.pack(fill="both", expand=True)
        body.grid_columnconfigure(0, weight=3)
        body.grid_columnconfigure(1, weight=2)

        left = tk.Frame(body, bg=COLORS["surface"], highlightthickness=1, highlightbackground=COLORS["border"], padx=16, pady=16)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        right = tk.Frame(body, bg=COLORS["surface"], highlightthickness=1, highlightbackground=COLORS["border"], padx=16, pady=16)
        right.grid(row=0, column=1, sticky="nsew")

        tk.Label(left, text="All Appointments", font=("Segoe UI", 14, "bold"), bg=COLORS["surface"], fg=COLORS["text"]).pack(anchor="w")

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

        btns = tk.Frame(left, bg=COLORS["surface"])
        btns.pack(anchor="w", pady=(12, 0))
        ttk.Button(btns, text="Refresh", style="Secondary.TButton", command=self.refresh).pack(side="left", padx=(0, 8))
        ttk.Button(btns, text="Load Selected", style="Secondary.TButton", command=self.load_selected).pack(side="left")

        tk.Label(right, text="Modify appointment", font=("Segoe UI", 14, "bold"), bg=COLORS["surface"], fg=COLORS["text"]).pack(anchor="w")

        form = tk.Frame(right, bg=COLORS["surface"])
        form.pack(anchor="w")
        for i, label in enumerate(["Date & time", "Doctor", "Patient", "Status"]):
            tk.Label(form, text=label, bg=COLORS["surface"], fg=COLORS["text"], font=("Segoe UI", 10, "bold")).grid(row=i, column=0, sticky="w", pady=7)

        self.dt_field = DateTimeField(form)
        self.doctor_combo = ttk.Combobox(form, state="readonly", width=28)
        self.patient_combo = ttk.Combobox(form, state="readonly", width=28)
        self.status_filter = ttk.Combobox(
            form,
            values=["Scheduled", "Completed", "Cancelled"],
            state="readonly",
            width=15
        )

        self.status_filter.set("Scheduled")

        self.dt_field.grid(row=0, column=1, sticky="w", pady=7)
        self.doctor_combo.grid(row=1, column=1, sticky="w", pady=7)
        self.patient_combo.grid(row=2, column=1, sticky="w", pady=7)
        self.status_filter.grid(row=3, column=1, sticky="w", pady=7)

        ttk.Button(right, text="Save Changes", command=self.save_changes).pack(anchor="w", pady=(16, 0))

        self.refresh_users()
        self.refresh()

    def clear_search(self) -> None:
        self.search_var.set("")
        self.refresh()

    def refresh_users(self) -> None:
        self.doctor_map = get_role_user_map("doctor")
        self.patient_map = get_role_user_map("patient")
        set_combo_values(self.doctor_combo, list(self.doctor_map))
        set_combo_values(self.patient_combo, list(self.patient_map))

    def refresh(self) -> None:
        search_term = self.search_var.get().strip()
        status = self.status_filter.get().strip()

        appointments = search_filter_appointments(
            term=search_term,
            status=status,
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
        dt_text, doctor_name, patient_name, _status = self.tree.item(str(appt_id), "values")
        load_datetime_widget(self.dt_field, dt_text)
        self.doctor_combo.set(doctor_name)
        self.patient_combo.set(patient_name)

    def save_changes(self) -> None:
        if self.selected_appt_id is None:
            messagebox.showwarning("No selection", "Load an appointment first.")
            return

        doctor_name = self.doctor_combo.get().strip()
        patient_name = self.patient_combo.get().strip()
        doctor_id = self.doctor_map.get(doctor_name)
        patient_id = self.patient_map.get(patient_name)
        status = self.status_filter.get().strip()

        if doctor_id is None or patient_id is None:
            messagebox.showerror("Invalid", "Choose a valid doctor and patient.")
            return

        try:
            appointment_dt = parse_datetime(self.dt_field.get_date(), self.dt_field.get_time())
        except ValueError:
            messagebox.showerror("Invalid", "Use a valid date and time.")
            return

        existing = get_appointment_by_id(self.selected_appt_id)
        if existing is None:
            messagebox.showerror("Missing", "Appointment could not be found.")
            return

        dt_text = appointment_dt.strftime("%Y-%m-%d %H:%M")
        if appointment_conflict_exists(dt_text, doctor_name, exclude_appt_id=self.selected_appt_id):
            messagebox.showerror("Conflict", "That doctor already has an appointment at this date and time.")
            return

        update_appointment(
            appt_id=self.selected_appt_id,
            appt_datetime=dt_text,
            doctor_name=doctor_name,
            patient_name=patient_name,
            doctor_user_id=doctor_id,
            patient_user_id=patient_id,
            status=status,
            actor_user=self.app.current_user,
        )
        messagebox.showinfo("Saved", "Appointment updated.")
        self.refresh()
